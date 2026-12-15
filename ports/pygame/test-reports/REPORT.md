# Orca Adventure Pygame port test report

- Generated: 2026-12-15T14:52:56+00:00
- Commit: `0c76353df78c5fd86f5a8ce18c80c71efb9cde6e` (`main`)
- Commit subject: Merge pull request #211 from testuserforme123777-byte/codex/fix-level20-parametrize-collection
- Total: 1425  ·  passed 1188  ·  failed 237  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (237)

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[4]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 4

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf6e6f0>
objective = {'required_states': [{'id': 'forecourt-magnet', 'state': 1}, {'id': 'forecourt-iron-relic', 'state': 1}, {'id': 'forec...state': 1}, {'id': 'gallery-mirror', 'state': 3}, {'id': 'court-mirror', 'state': 2}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-4-1', kind='powerup', x=540.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2060.0, y=409.0, power_up=None), Collectible(id='badge-4', kind='badge', x=2100.0, y=386.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'forecourt-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden'..._state': False, ...}, {'external': False, 'hidden': False, 'id': 'forecourt-iron-relic', 'initial_state': 0, ...}, ...)
movable_object_ids = ('forecourt-iron-relic', 'sentinel-shield'), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 2, 'maxSegments': 64, 'mirrors': [{'deviceId': 'forecourt-mirror', 'normals': [[1.0, 0.0], [-0.089, 0.9...65476]], 'radius': 26.0, 'x': 3650.0, ...}], 'obstacles': [{'blocksLight': True, 'object_id': 'sentinel-shield'}], ...}
ecosystem_fields = (), current_zones = 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[7]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 7

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd8cb0>
objective = {'acoustic_memory': {'bounds': {'h': 230.0, 'w': 660.0, 'x': 2050.0, 'y': 200.0}, 'console': {'radius': 120.0, 'x': 23...te': True}, {'id': 'vault-beacon', 'state': True}, {'id': 'resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'material': 'hollow', 'w': 120.0, ...})
sonar_range = 760.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = N
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[9]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 9

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf6fb90>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = N
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[13]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 13

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacdbdd0>
objective = {'required_states': [{'id': 'shore-mirror', 'state': 1}, {'id': 'blue-mirror', 'state': 3}, {'id': 'hidden-frost-recei...: 2}, {'id': 'shore-prism', 'state': True}, {'id': 'shore-ice-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-13-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2030.0, y=465.0, power_up=None), Collectible(id='badge-13', kind='badge', x=2305.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden': Fa...l_state': False, ...}, {'external': False, 'hidden': False, 'id': 'shore-ice-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 4, 'maxSegments': 24, 'mirrors': [{'deviceId': 'shore-mirror', 'normals': [[1.0, 0.0], [-0.107, 0.994]]...irror', 'normals': [[1.0, 0.0], [1.0, 0.0], [-0.056, 0.998]], 'radius': 28.0, 'x': 3980.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = No
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[15]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 15

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce028530>
objective = {'boss_station': {'cooldown_seconds': 1.3000000000000003, 'hint': 'ICE LEVIATHAN HEART EXPOSED — FIRE!', 'min_safe_sec...te': True}, {'id': 'prism-wheel', 'state': 2}, {'id': 'aurora-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-15-1', kind='powerup', x=700.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-15', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'low-beacon', 'initial_state': False, ...}, {'external': False, 'hidden': ...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'aurora-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[16]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 16

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce39f050>
objective = {'required_states': [{'id': 'north-station-valve', 'state': True}, {'id': 'north-pressure-core', 'state': 1}, {'id': '... 'hidden-sponge-receiver', 'state': True}, {'id': 'lower-lock-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-16-1', kind='powerup', x=760.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2040.0, y=465.0, power_up=None), Collectible(id='badge-16', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'north-station-valve', 'initial_state': False, ...}, {'external': False, '..._state': False, ...}, {'external': False, 'hidden': False, 'id': 'lower-lock-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[17]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 17

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce02aae0>
objective = {'required_states': [{'id': 'hidden-smoker-receiver', 'state': True}, {'id': 'west-basalt-baffle', 'state': 2}, {'id':...1}, {'id': 'smoker-cradle', 'state': True}, {'id': 'east-basalt-baffle', 'state': 3}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-17-1', kind='powerup', x=680.0, y=330.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2100.0, y=465.0, power_up=None), Collectible(id='badge-17', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'hidden-smoker-receiver', 'initial_state': False, ...}, {'external': False,...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'east-basalt-baffle', 'initial_state': 0, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[18]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 18

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf6e3c0>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 1.3, 'device_id': 'hadal-sovereign-station', 'hint': 'PRES...ate': True}, {'id': 'light-coil', 'state': 3}, {'id': 'intake-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-18-1', kind='powerup', x=700.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2180.0, y=465.0, power_up=None), Collectible(id='badge-18', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'intake-valve', 'initial_state': False, ...}, {'external': False, 'hidden'...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'intake-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[1]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 1

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce00b230>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr... 'state': True}, {'id': 'reef-anemone', 'state': True}, {'id': 'gate-bud', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2200.0, y=415.0, power_up=None), Collectible(id='badge-1', kind='badge', x=2740.0, y=378.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'outer-bud', 'initial_state': False, ...}, {'external': False, 'hidden': F...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'reef-anemone', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_z
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[2]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 2

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf62240>
objective = {'required_states': [{'id': 'blue-anemone', 'state': True}, {'id': 'crosscurrent-anemone', 'state': True}, {'id': 'hol...ags': ['attractible', 'repellible', 'lureable', 'flee_light'], 'follow_seconds': 8.0, ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-2-1', kind='powerup', x=960.0, y=270.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1828.0, y=465.0, power_up=None), Collectible(id='badge-2', kind='badge', x=2020.0, y=384.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'blue-anemone', 'initial_state': False, ...}, {'external': False, 'hidden'...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'garden-lantern', 'initial_state': False, ...}, ...)
movable_object_ids = ('garden-shell-weight',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[3]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 3

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce02a7b0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr...te': True}, {'id': 'deep-echo-shell', 'state': True}, {'id': 'root-heart', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-3-1', kind='powerup', x=680.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2168.0, y=465.0, power_up=None), Collectible(id='badge-3', kind='badge', x=2355.0, y=391.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-heart', 'initial_state': False, ...}, {'external': False, 'hidden': ...', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-heart', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_z
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[5]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 5

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce00a0c0>
objective = {'required_states': [{'id': 'reservoir-gate', 'state': True}, {'id': 'west-current-gate', 'state': True}, {'id': 'arch...hive-magnetic-cradle', 'state': True}, {'id': 'east-waterwheel-gate', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-5-1', kind='powerup', x=900.0, y=365.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1900.0, y=465.0, power_up=None), Collectible(id='badge-5', kind='badge', x=2025.0, y=360.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'reservoir-gate', 'initial_state': False, ...}, {'external': False, 'hidde..._state': 0, ...}, {'external': False, 'hidden': False, 'id': 'east-waterwheel-gate', 'initial_state': False, ...}, ...)
movable_object_ids = ('archive-iron-relic',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[6]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 6

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce028fe0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'COLOSSUS RUNE CORE EXPOSED — FIRE!', 'requires_complete': True, 't...': 'colossus-core-cradle-east', 'state': True}, {'id': 'weight-gallery', 'state': 1}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-6-1', kind='powerup', x=650.0, y=355.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-6', kind='badge', x=2350.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'weight-gallery', 'initial_state': 0, ...}, {'external': False, 'hidden': ...nitial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'colossus-attractor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('colossus-magnetic-core',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosyst
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[8]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 8

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce39f500>
objective = {'required_states': [{'id': 'basalt-baffle-a', 'state': 1}, {'id': 'basalt-baffle-b', 'state': 3}, {'id': 'crystal-regulator', 'state': True}, {'id': 'rift-vent', 'state': 2}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[10]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 10

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce02c740>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[11]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 11

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce0177d0>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[12]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 12

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf5c7d0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'KELP GUARDIAN ROOT HEART EXPOSED — FIRE!', 'requires_complete': Tr...e}, {'id': 'spore-pillar-b', 'state': True}, {'id': 'spore-pillar-c', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-12-1', kind='powerup', x=652.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2200.0, y=465.0, power_up=None), Collectible(id='badge-12', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-valve', 'initial_state': False, ...}, {'external': False, 'hidden': ...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'spore-pillar-c', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[14]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 14

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdaaee70>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[19]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 19

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf5dbb0>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[20]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 20

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce0167e0>
objective = {'campaign_runtime': {'east_weight_gate': [{'id': 'root-current-valve', 'state': True}, {'id': 'hidden-root-rune-b', '...: 'yggdrasil-repel-anchor', 'state': 2}, {'id': 'hidden-root-rune-a', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-20-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-20-5', kind='checkpoint', x=2070.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-root-weight', 'initial_state': 0, ...}, {'external': False, 'hidden'...ial_state': 0, ...}, {'external': False, 'hidden': True, 'id': 'hidden-root-rune-a', 'initial_state': False, ...}, ...)
movable_object_ids = ('west-root-weight', 'east-root-weight'), echo_surfaces = (), sonar_range = 900.0, light_network 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[21]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 21

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
>       custom = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:135: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad7a0c0>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields
```

### FAILED: tests.test_campaign_current_echo_parity :: test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign[origin0-expected_ids0-expected_intensity0]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
origin = (1900.0, 320.0), expected_ids = {'sound-absorbing-wall'}, expected_intensity = {'sound-absorbing-wall': 0.52}

    @pytest.mark.parametrize(
        ("origin", "expected_ids", "expected_intensity"),
        [
            ((1900.0, 320.0), {"sound-absorbing-wall"}, {"sound-absorbing-wall": 0.52}),
            (
                (2070.0, 210.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
            (
                (2070.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 0.92,
                },
            ),
            (
                (2450.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52 * (1.0 - 0.08),
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
        ],
    )
    def test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign(
        origin: tuple[float, float],
        expected_ids: set[str],
        expected_intensity: dict[str, float],
    ) -> None:
        document = from_campaign_level(create_campaign_level(7))
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=7)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:245: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad79
```

### FAILED: tests.test_campaign_current_echo_parity :: test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign[origin1-expected_ids1-expected_intensity1]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
origin = (2070.0, 210.0), expected_ids = {'memory-east-hollow', 'memory-west-stone', 'sound-absorbing-wall'}
expected_intensity = {'memory-east-hollow': 1.0, 'memory-west-stone': 0.9, 'sound-absorbing-wall': 0.52}

    @pytest.mark.parametrize(
        ("origin", "expected_ids", "expected_intensity"),
        [
            ((1900.0, 320.0), {"sound-absorbing-wall"}, {"sound-absorbing-wall": 0.52}),
            (
                (2070.0, 210.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
            (
                (2070.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 0.92,
                },
            ),
            (
                (2450.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52 * (1.0 - 0.08),
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
        ],
    )
    def test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign(
        origin: tuple[float, float],
        expected_ids: set[str],
        expected_intensity: dict[str, float],
    ) -> None:
        document = from_campaign_level(create_campaign_level(7))
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=7)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:245: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign[origin2-expected_ids2-expected_intensity2]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
origin = (2070.0, 320.0), expected_ids = {'memory-east-hollow', 'memory-west-stone', 'sound-absorbing-wall'}
expected_intensity = {'memory-east-hollow': 0.92, 'memory-west-stone': 0.9, 'sound-absorbing-wall': 0.52}

    @pytest.mark.parametrize(
        ("origin", "expected_ids", "expected_intensity"),
        [
            ((1900.0, 320.0), {"sound-absorbing-wall"}, {"sound-absorbing-wall": 0.52}),
            (
                (2070.0, 210.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
            (
                (2070.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 0.92,
                },
            ),
            (
                (2450.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52 * (1.0 - 0.08),
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
        ],
    )
    def test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign(
        origin: tuple[float, float],
        expected_ids: set[str],
        expected_intensity: dict[str, float],
    ) -> None:
        document = from_campaign_level(create_campaign_level(7))
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=7)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:245: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_campaign_current_echo_parity :: test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign[origin3-expected_ids3-expected_intensity3]

- Where: `tests.test_campaign_current_echo_parity`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
origin = (2450.0, 320.0), expected_ids = {'memory-east-hollow', 'memory-west-stone', 'sound-absorbing-wall'}
expected_intensity = {'memory-east-hollow': 1.0, 'memory-west-stone': 0.9, 'sound-absorbing-wall': 0.47840000000000005}

    @pytest.mark.parametrize(
        ("origin", "expected_ids", "expected_intensity"),
        [
            ((1900.0, 320.0), {"sound-absorbing-wall"}, {"sound-absorbing-wall": 0.52}),
            (
                (2070.0, 210.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
            (
                (2070.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52,
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 0.92,
                },
            ),
            (
                (2450.0, 320.0),
                {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
                {
                    "sound-absorbing-wall": 0.52 * (1.0 - 0.08),
                    "memory-west-stone": 0.90,
                    "memory-east-hollow": 1.00,
                },
            ),
        ],
    )
    def test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign(
        origin: tuple[float, float],
        expected_ids: set[str],
        expected_intensity: dict[str, float],
    ) -> None:
        document = from_campaign_level(create_campaign_level(7))
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=7)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_campaign_current_echo_parity.py:245: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_custom_environment :: test_custom_breath_profile_round_trips_and_drains_refills

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_breath_profile_round_trips_and_drains_refills() -> None:
        data = environment_level()
        assert not [issue for issue in validate_level(data) if issue.severity == "error"]
        level = to_campaign_level(data)
        assert level.breath_profile == data["breath_profile"]
        assert from_campaign_level(level)["breath_profile"] == data["breath_profile"]
    
>       game = Game(custom_level=level, custom_objective=data["objective"])

tests/test_custom_environment.py:85: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce028590>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        s
```

### FAILED: tests.test_custom_environment :: test_custom_pressure_profile_reuses_depth_protection_and_gated_fields

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_pressure_profile_reuses_depth_protection_and_gated_fields() -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"])

tests/test_custom_environment.py:98: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdcf7cb0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "
```

### FAILED: tests.test_custom_environment :: test_custom_pressure_environment_tracks_both_coop_divers_independently

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_pressure_environment_tracks_both_coop_divers_independently() -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"], coop=True)

tests/test_custom_environment.py:152: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdcf6930>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
    
```

### FAILED: tests.test_custom_environment :: test_custom_breath_environment_keeps_coop_air_recovery_and_damage_independent

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_breath_environment_keeps_coop_air_recovery_and_damage_independent() -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"], coop=True)

tests/test_custom_environment.py:181: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdcf63f0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]
```

### FAILED: tests.test_custom_environment :: test_custom_coop_respawn_resets_only_fallen_divers_environment_state[0]

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
falling_index = 0

    @pytest.mark.parametrize("falling_index", [0, 1])
    def test_custom_coop_respawn_resets_only_fallen_divers_environment_state(falling_index: int) -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"], coop=True)

tests/test_custom_environment.py:220: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caed85c0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_pos
```

### FAILED: tests.test_custom_environment :: test_custom_coop_respawn_resets_only_fallen_divers_environment_state[1]

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
falling_index = 1

    @pytest.mark.parametrize("falling_index", [0, 1])
    def test_custom_coop_respawn_resets_only_fallen_divers_environment_state(falling_index: int) -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"], coop=True)

tests/test_custom_environment.py:220: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caedb2f0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_pos
```

### FAILED: tests.test_custom_environment :: test_custom_coop_checkpoint_recovery_resets_both_divers_environment_state

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_coop_checkpoint_recovery_resets_both_divers_environment_state() -> None:
        data = environment_level()
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective=data["objective"], coop=True)

tests/test_custom_environment.py:254: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caedbdd0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'dome-switch', 'label': 'Dome switch', 'x': 120, 'y': 120},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
 
```

### FAILED: tests.test_custom_level :: test_game_accepts_custom_level_without_campaign_puzzle

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_game_accepts_custom_level_without_campaign_puzzle() -> None:
        level = to_campaign_level(sample_level())
>       game = Game(custom_level=level, custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:181: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caedaae0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_ru
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_collect_n_objective

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_collect_n_objective() -> None:
        level = to_campaign_level(sample_level())
>       game = Game(custom_level=level, custom_objective={"type": "collect_n", "count": 1})

tests/test_custom_level.py:189: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb33ac60>, objective = {'count': 1, 'type': 'collect_n'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campa
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[13]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 13

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
            assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
            assert len(profile["pockets"]) == 5
            assert profile["pockets"][0] == {
                "id": "ice-air-pocket-1", "x": 385.0, "y": 70.0, "w": 190.0, "h": 180.0,
            }
            assert profile["max_air"] == 100.0
            assert "pressure_profile" not in document
        elif number == 16:
            profile = document["pressure_profile"]
            assert "zone" not in profile
            assert profile["fields"] == [{
                "id": "sponge-gallery-pressure", "x": 1900.0, "y": 280.0,
                "w": 820.0, "h": 180.0, "vx": 92.0, "vy": -12.0,
                "strength": 1.0, "device_id": "hidden-sponge-receiver",
                "device_value": True,
            }]
            assert "breath_profile" not in document
        else:
            profile = document["pressure_profile"]
            assert profile["zone"] == [0.0, 70.0, 4800.0, 410.0]
            assert [dome["id"] for dome in profile["domes"]] == [
                "hadal-18-entry-dome", "hadal-18-intake-dome",
                "hadal-18-coil-dome", "hadal-18-engine-dome",
            ]
            assert [field["id"] for field in profile["fields"]] == [
                "engine-lift-pressure", "engine-crossflow-pressure",
            ]
            assert profile["emitters"][0]["id"] == "engine-pressure-coil"
            assert profile["emitters"][0]["device_id"] == "pressure-coil"
            assert profile["relays"][0]["id"] == "engine-crossflow-relay"
            assert profile["relays"][0]["emitter_id"] == "engine-pressure-coil"
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
        assert imported.breath_profile == document.get("breath_profile")
        assert imported.pressure_profile == document.get("pressure_profile")
>       game = Game(custom_level=imported)

tests/test_custom_level.py:271: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[16]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 16

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
            assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
            assert len(profile["pockets"]) == 5
            assert profile["pockets"][0] == {
                "id": "ice-air-pocket-1", "x": 385.0, "y": 70.0, "w": 190.0, "h": 180.0,
            }
            assert profile["max_air"] == 100.0
            assert "pressure_profile" not in document
        elif number == 16:
            profile = document["pressure_profile"]
            assert "zone" not in profile
            assert profile["fields"] == [{
                "id": "sponge-gallery-pressure", "x": 1900.0, "y": 280.0,
                "w": 820.0, "h": 180.0, "vx": 92.0, "vy": -12.0,
                "strength": 1.0, "device_id": "hidden-sponge-receiver",
                "device_value": True,
            }]
            assert "breath_profile" not in document
        else:
            profile = document["pressure_profile"]
            assert profile["zone"] == [0.0, 70.0, 4800.0, 410.0]
            assert [dome["id"] for dome in profile["domes"]] == [
                "hadal-18-entry-dome", "hadal-18-intake-dome",
                "hadal-18-coil-dome", "hadal-18-engine-dome",
            ]
            assert [field["id"] for field in profile["fields"]] == [
                "engine-lift-pressure", "engine-crossflow-pressure",
            ]
            assert profile["emitters"][0]["id"] == "engine-pressure-coil"
            assert profile["emitters"][0]["device_id"] == "pressure-coil"
            assert profile["relays"][0]["id"] == "engine-crossflow-relay"
            assert profile["relays"][0]["emitter_id"] == "engine-pressure-coil"
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
        assert imported.breath_profile == document.get("breath_profile")
        assert imported.pressure_profile == document.get("pressure_profile")
>       game = Game(custom_level=imported)

tests/test_custom_level.py:271: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[18]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 18

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
            assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
            assert len(profile["pockets"]) == 5
            assert profile["pockets"][0] == {
                "id": "ice-air-pocket-1", "x": 385.0, "y": 70.0, "w": 190.0, "h": 180.0,
            }
            assert profile["max_air"] == 100.0
            assert "pressure_profile" not in document
        elif number == 16:
            profile = document["pressure_profile"]
            assert "zone" not in profile
            assert profile["fields"] == [{
                "id": "sponge-gallery-pressure", "x": 1900.0, "y": 280.0,
                "w": 820.0, "h": 180.0, "vx": 92.0, "vy": -12.0,
                "strength": 1.0, "device_id": "hidden-sponge-receiver",
                "device_value": True,
            }]
            assert "breath_profile" not in document
        else:
            profile = document["pressure_profile"]
            assert profile["zone"] == [0.0, 70.0, 4800.0, 410.0]
            assert [dome["id"] for dome in profile["domes"]] == [
                "hadal-18-entry-dome", "hadal-18-intake-dome",
                "hadal-18-coil-dome", "hadal-18-engine-dome",
            ]
            assert [field["id"] for field in profile["fields"]] == [
                "engine-lift-pressure", "engine-crossflow-pressure",
            ]
            assert profile["emitters"][0]["id"] == "engine-pressure-coil"
            assert profile["emitters"][0]["device_id"] == "pressure-coil"
            assert profile["relays"][0]["id"] == "engine-crossflow-relay"
            assert profile["relays"][0]["emitter_id"] == "engine-pressure-coil"
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
        assert imported.breath_profile == document.get("breath_profile")
        assert imported.pressure_profile == document.get("pressure_profile")
>       game = Game(custom_level=imported)

tests/test_custom_level.py:271: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
```

### FAILED: tests.test_custom_level :: test_custom_pressure_profile_executes_gated_fields_and_emitter_relay

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_pressure_profile_executes_gated_fields_and_emitter_relay() -> None:
        document = sample_level()
        document["puzzle_devices"] = [{
            "id": "pressure-coil", "label": "Pressure coil", "x": 240, "y": 200,
            "initial_state": True,
        }]
        document["pressure_profile"] = {
            "emitters": [{
                "id": "test-emitter", "device_id": "pressure-coil", "x": 80.0, "y": 200.0,
                "direction": [1.0, 0.0], "range": 500.0, "half_angle": 1.0,
                "strength": 100.0, "cooldown": 1.0,
            }],
            "relays": [{
                "id": "test-relay", "emitter_id": "test-emitter", "x": 200.0, "y": 200.0,
                "direction": [0.0, 1.0], "range": 300.0, "half_angle": 1.0,
                "strength_multiplier": 0.5,
            }],
            "fields": [{
                "id": "test-field", "x": 60.0, "y": 180.0, "w": 300.0, "h": 100.0,
                "vx": 50.0, "vy": 0.0, "device_id": "pressure-coil", "device_value": True,
            }],
        }
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:322: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caed8f80>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'pressure-coil', 'initial_state': True, 'label': 'Pressure coil', 'x': 240, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str,
```

### FAILED: tests.test_custom_level :: test_level_three_campaign_import_requires_all_four_hearts

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_three_campaign_import_requires_all_four_hearts() -> None:
        document = from_campaign_level(create_campaign_level(3))
        expected = [
            {"id": "tide-heart", "state": True},
            {"id": "glow-heart", "state": True},
            {"id": "deep-echo-shell", "state": True},
            {"id": "root-heart", "state": True},
        ]
    
        assert document["objective"] == {
            "type": "complete_devices",
            "required_states": expected,
            "boss_station": {
                "trigger": "sonar", "requires_complete": True,
                "window_seconds": 2.2, "cooldown_seconds": 0.0,
                "hint": "CORAL WARDEN CORE EXPOSED — FIRE!",
            },
        }
    
>       game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:352: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb319fa0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr...te': True}, {'id': 'deep-echo-shell', 'state': True}, {'id': 'root-heart', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-3-1', kind='powerup', x=680.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2168.0, y=465.0, power_up=None), Collectible(id='badge-3', kind='badge', x=2355.0, y=391.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-heart', 'initial_state': False, ...}, {'external': False, 'hidden': ...', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-heart', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -12.0, 'h': 170.0
```

### FAILED: tests.test_custom_level :: test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian[dash-1.0-False-False]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
dash_state = 'dash', attack_timer = 1.0, defeated = False, expected_ready = False

    @pytest.mark.parametrize(
        ("dash_state", "attack_timer", "defeated", "expected_ready"),
        [
            ("dash", 1.0, False, False),
            (None, 0.2, False, False),
            (None, 1.0, True, False),
            (None, 1.0, False, True),
        ],
    )
    def test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian(
        dash_state: str | None,
        attack_timer: float,
        defeated: bool,
        expected_ready: bool,
    ) -> None:
>       puzzle = CustomLevelPuzzle({
            "type": "defeat_boss",
            "boss_station": {
                "trigger": "device",
                "device_id": "pressure-core",
                "active_state": True,
                "window_seconds": 2.4,
                "cooldown_seconds": 3.6,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
            },
        })

tests/test_custom_level.py:410: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad7ac60>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 3.6, 'device_id': 'pressure-core', 'min_boss_recovery_seconds': 0.5, ...}, 'type': 'defeat_boss'}, collectibles = ()
enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposur
```

### FAILED: tests.test_custom_level :: test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian[None-0.2-False-False]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
dash_state = None, attack_timer = 0.2, defeated = False, expected_ready = False

    @pytest.mark.parametrize(
        ("dash_state", "attack_timer", "defeated", "expected_ready"),
        [
            ("dash", 1.0, False, False),
            (None, 0.2, False, False),
            (None, 1.0, True, False),
            (None, 1.0, False, True),
        ],
    )
    def test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian(
        dash_state: str | None,
        attack_timer: float,
        defeated: bool,
        expected_ready: bool,
    ) -> None:
>       puzzle = CustomLevelPuzzle({
            "type": "defeat_boss",
            "boss_station": {
                "trigger": "device",
                "device_id": "pressure-core",
                "active_state": True,
                "window_seconds": 2.4,
                "cooldown_seconds": 3.6,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
            },
        })

tests/test_custom_level.py:410: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad79940>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 3.6, 'device_id': 'pressure-core', 'min_boss_recovery_seconds': 0.5, ...}, 'type': 'defeat_boss'}, collectibles = ()
enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_
```

### FAILED: tests.test_custom_level :: test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian[None-1.0-True-False]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
dash_state = None, attack_timer = 1.0, defeated = True, expected_ready = False

    @pytest.mark.parametrize(
        ("dash_state", "attack_timer", "defeated", "expected_ready"),
        [
            ("dash", 1.0, False, False),
            (None, 0.2, False, False),
            (None, 1.0, True, False),
            (None, 1.0, False, True),
        ],
    )
    def test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian(
        dash_state: str | None,
        attack_timer: float,
        defeated: bool,
        expected_ready: bool,
    ) -> None:
>       puzzle = CustomLevelPuzzle({
            "type": "defeat_boss",
            "boss_station": {
                "trigger": "device",
                "device_id": "pressure-core",
                "active_state": True,
                "window_seconds": 2.4,
                "cooldown_seconds": 3.6,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
            },
        })

tests/test_custom_level.py:410: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad79100>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 3.6, 'device_id': 'pressure-core', 'min_boss_recovery_seconds': 0.5, ...}, 'type': 'defeat_boss'}, collectibles = ()
enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_b
```

### FAILED: tests.test_custom_level :: test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian[None-1.0-False-True]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
dash_state = None, attack_timer = 1.0, defeated = False, expected_ready = True

    @pytest.mark.parametrize(
        ("dash_state", "attack_timer", "defeated", "expected_ready"),
        [
            ("dash", 1.0, False, False),
            (None, 0.2, False, False),
            (None, 1.0, True, False),
            (None, 1.0, False, True),
        ],
    )
    def test_boss_station_recovery_gate_requires_a_live_non_attacking_guardian(
        dash_state: str | None,
        attack_timer: float,
        defeated: bool,
        expected_ready: bool,
    ) -> None:
>       puzzle = CustomLevelPuzzle({
            "type": "defeat_boss",
            "boss_station": {
                "trigger": "device",
                "device_id": "pressure-core",
                "active_state": True,
                "window_seconds": 2.4,
                "cooldown_seconds": 3.6,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
            },
        })

tests/test_custom_level.py:410: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd887a0>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 3.6, 'device_id': 'pressure-core', 'min_boss_recovery_seconds': 0.5, ...}, 'type': 'defeat_boss'}, collectibles = ()
enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_b
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_objectives_cover_badges_enemies_and_boss

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_objectives_cover_badges_enemies_and_boss() -> None:
        data = sample_level()
        data["collectibles"].append({"id": "badge-1", "kind": "badge", "x": 540, "y": 350})
        level = to_campaign_level(data)
>       badge_puzzle = CustomLevelPuzzle({"type": "collect_all_badges"}, level.collectibles)

tests/test_custom_level.py:439: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd8b410>, objective = {'type': 'collect_all_badges'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='badge-1', kind='badge', x=540.0, y=350.0, power_up=None)), enemy_count = 0
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
       
```

### FAILED: tests.test_custom_level :: test_custom_boss_uses_arena_and_waits_for_boss_defeat

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_boss_uses_arena_and_waits_for_boss_defeat() -> None:
        data = sample_level()
        data["boss"] = {"id": "coral-warden"}
        data["objective"] = {"type": "defeat_boss"}
>       game = Game(custom_level=to_campaign_level(data), custom_objective=data["objective"])

tests/test_custom_level.py:460: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd89580>, objective = {'type': 'defeat_boss'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(sel
```

### FAILED: tests.test_custom_level :: test_custom_completion_does_not_mutate_campaign_save_defaults

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_completion_does_not_mutate_campaign_save_defaults() -> None:
        before = default_save()
        data = sample_level()
>       game = Game(custom_level=to_campaign_level(data), custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:474: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd88470>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
         
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_devices_are_editable_and_execute_dependencies

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_devices_are_editable_and_execute_dependencies() -> None:
        from types import SimpleNamespace
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        document = sample_level()
        document["puzzle_devices"] = [
            {"id": "reef-switch", "label": "Reef switch", "x": 300, "y": 360,
             "initial_state": False, "interaction_radius": 120},
            {"id": "gate", "label": "Gate", "x": 350, "y": 360,
             "initial_state": False, "requires": [{"id": "reef-switch", "state": True}]},
        ]
        level = to_campaign_level(document)
>       game = Game(custom_level=level, custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:1340: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd0d160>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'reef-switch', 'initial_state': False, 'interaction_radius': 120, 'label': 'Reef switch', ...}, {'id': 'gate', 'initial_state': False, 'label': 'Gate', 'requires': [{'id': 'reef-switch', 'state': True}], ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_prof
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_device_dependency_blocks_interaction_until_ready

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_device_dependency_blocks_interaction_until_ready() -> None:
        from types import SimpleNamespace
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit"},
            devices=[
                {"id": "first", "label": "First", "x": 100, "y": 100},
                {"id": "second", "label": "Second", "x": 110, "y": 100,
                 "requires": [{"id": "first", "state": True}]},
            ],
        )

tests/test_custom_level.py:1359: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb31a630>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = [{'id': 'first', 'label': 'First', 'x': 100, 'y': 100}, {'id': 'second', 'label': 'Second', 'requires': [{'id': 'first', 'state': True}], 'x': 110, ...}], movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.camp
```

### FAILED: tests.test_custom_level :: test_custom_movable_objects_run_push_physics_and_track_authored_stops

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_movable_objects_run_push_physics_and_track_authored_stops() -> None:
        document = sample_level()
        document["movable_objects"] = [{
            "id": "iron-relic",
            "x": 420.0,
            "y": 360.0,
            "w": 64.0,
            "h": 52.0,
            "bounds": [300.0, 620.0, 300.0, 430.0],
            "stops": [[420.0, 360.0], [560.0, 360.0]],
            "snap_radius": 28.0,
            "field_response_tags": ["magnetic", "pushable"],
        }]
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:1558: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd0d160>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = ('iron-relic',), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_
```

### FAILED: tests.test_custom_level :: test_custom_movable_objects_are_absent_when_level_has_none

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_movable_objects_are_absent_when_level_has_none() -> None:
>       game = Game(custom_level=to_campaign_level(sample_level()))

tests/test_custom_level.py:1575: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb3072c0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
        elif
```

### FAILED: tests.test_custom_level :: test_custom_movable_object_push_respects_solid_platforms

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_movable_object_push_respects_solid_platforms() -> None:
        document = sample_level()
        document["platforms"].append({
            "id": "relic-blocker", "x": 454, "y": 300, "w": 40, "h": 120,
            "one_way": False, "angle": 0.0,
        })
        document["movable_objects"] = [{
            "id": "iron-relic", "x": 420, "y": 360, "w": 64, "h": 52,
            "bounds": [300, 620, 300, 430], "stops": [[420, 360], [560, 360]],
            "snap_radius": 28,
        }]
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:1592: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb306f90>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = ('iron-relic',), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        sel
```

### FAILED: tests.test_custom_level :: test_custom_magnetic_fields_validate_references_and_drive_movable_objects

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_magnetic_fields_validate_references_and_drive_movable_objects() -> None:
        data = sample_level()
        data["puzzle_devices"] = [{
            "id": "north-polarity", "label": "North polarity", "x": 300,
            "y": 200, "initial_state": 1,
        }]
        data["movable_objects"] = [{
            "id": "iron-core", "x": 200, "y": 200, "w": 40, "h": 40,
            "bounds": [100, 500, 100, 400], "stops": [[200, 200], [300, 200]],
        }]
        data["movable_fields"] = [{
            "id": "north-magnet", "controller_id": "north-polarity",
            "x": 400, "y": 200, "radius": 400, "strength": 120,
            "object_ids": ["iron-core"], "requires": [],
        }]
        level = to_campaign_level(data)
>       game = Game(custom_level=level, custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:1615: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacfc590>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'north-polarity', 'initial_state': 1, 'label': 'North polarity', 'x': 300, ...},), movable_object_ids = ('iron-core',), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile"
```

### FAILED: tests.test_custom_level :: test_imported_archive_field_obeys_campaign_activation_gate

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_imported_archive_field_obeys_campaign_activation_gate() -> None:
        document = from_campaign_level(create_campaign_level(5))
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:1652: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caed93a0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-5-1', kind='powerup', x=900.0, y=365.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1900.0, y=465.0, power_up=None), Collectible(id='badge-5', kind='badge', x=2025.0, y=360.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'reservoir-gate', 'initial_state': False, ...}, {'external': False, 'hidde..._state': 0, ...}, {'external': False, 'hidden': False, 'id': 'east-waterwheel-gate', 'initial_state': False, ...}, ...)
movable_object_ids = ('archive-iron-relic',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': -130.0, 'flow_y': 0... 'flow_x': 145.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': 130.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_device_can_require_a_movable_object_stop

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_device_can_require_a_movable_object_stop() -> None:
        from types import SimpleNamespace
    
        document = sample_level()
        document["movable_objects"] = [{
            "id": "iron-relic", "x": 420, "y": 360, "w": 64, "h": 52,
            "bounds": [300, 620, 300, 430], "stops": [[420, 360], [560, 360]],
        }]
        document["puzzle_devices"] = [{
            "id": "relic-gate", "label": "Relic gate", "x": 700, "y": 360,
            "requires": [{"id": "object:iron-relic", "state": 1}],
        }]
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        level = to_campaign_level(document)
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit"}, devices=level.puzzle_devices,
            movable_object_ids=[item["id"] for item in level.movable_objects],
        )

tests/test_custom_level.py:1755: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce000680>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = ({'id': 'relic-gate', 'label': 'Relic gate', 'requires': [{'id': 'object:iron-relic', 'state': 1}], 'x': 700, ...},), movable_object_ids = ['iron-relic'], echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.
```

### FAILED: tests.test_custom_level :: test_renderer_draws_custom_movable_objects_and_authored_routes

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_renderer_draws_custom_movable_objects_and_authored_routes() -> None:
        import pygame
        from orca_game.renderer import Renderer
    
        pygame.font.init()
        document = sample_level()
        document["movable_objects"] = [{
            "id": "iron-relic", "x": 420, "y": 360, "w": 64, "h": 52,
            "bounds": [300, 620, 300, 430], "stops": [[420, 360], [560, 360]],
        }]
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:1788: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb307a10>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = ('iron-relic',), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.fros
```

### FAILED: tests.test_custom_level :: test_level_six_ecosystem_fields_import_and_run_in_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_six_ecosystem_fields_import_and_run_in_custom_runtime() -> None:
        authored = create_campaign_level(6)
        document = from_campaign_level(authored)
        assert len(document["ecosystem_fields"]) == 2
        assert {field["id"] for field in document["ecosystem_fields"]} == {
            "colossus-west-attractor", "colossus-east-repeller",
        }
        west = next(field for field in document["ecosystem_fields"] if field["id"] == "colossus-west-attractor")
        east = next(field for field in document["ecosystem_fields"] if field["id"] == "colossus-east-repeller")
        assert (west["source_id"], west["source_value"]) == ("colossus-attractor", 1)
        assert (east["source_id"], east["source_value"]) == ("colossus-repeller", 2)
        core = next(item for item in document["movable_objects"] if item["id"] == "colossus-magnetic-core")
        assert set(core["field_response_tags"]) == {"attractible", "repellible"}
        restored = loads_level(dumps_level(document))
        assert restored["ecosystem_fields"] == document["ecosystem_fields"]
        imported = to_campaign_level(restored)
        assert imported.ecosystem_fields == tuple(document["ecosystem_fields"])
    
>       game = Game(custom_level=imported, custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:1817: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb305580>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-6-1', kind='powerup', x=650.0, y=355.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-6', kind='badge', x=2350.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'weight-gallery', 'initial_state': 0, ...}, {'external': False, 'hidden': ...nitial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'colossus-attractor', 'initial_st
```

### FAILED: tests.test_custom_level :: test_level_six_current_zones_are_extracted_and_state_gated

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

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
>       game = Game(custom_level=level, custom_objective={"type": "reach_exit"})

tests/test_custom_level.py:1851: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb3072c0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-6-1', kind='powerup', x=650.0, y=355.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-6', kind='badge', x=2350.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'weight-gallery', 'initial_state': 0, ...}, {'external': False, 'hidden': ...nitial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'colossus-attractor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('colossus-magnetic-core',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='colossus-west-attractor', type='attract', center=(1800.0, 350.0), radius=650, strength=900, falloff='li...le'}), source_id='colossus-repeller', source_value=2, when=None, enabled=True, max_acceleration=900, occlusion='none'))
current_zones = ({'flow_x': 90.0, 'flow_y': -12.0, 'h': 175.0, 'id': 'colossus-upper-current', ...}, {'flow_x': 105.0, 'flow_y': 12.0, 'h': 175.0, 'id': 'colossus-lo
```

### FAILED: tests.test_custom_level :: test_level_seven_echo_surfaces_import_and_custom_sonar_reveal

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_seven_echo_surfaces_import_and_custom_sonar_reveal() -> None:
        document = from_campaign_level(create_campaign_level(7))
        assert len(document["echo_surfaces"]) == 5
        assert document["sonar_range"] == 760.0
        assert {surface["material"] for surface in document["echo_surfaces"]} == {"stone", "hollow", "absorbing"}
        level = to_campaign_level(loads_level(dumps_level(document)))
>       game = Game(custom_level=level)

tests/test_custom_level.py:1973: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb306ea0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'material': 'hollow', 'w': 120.0, ...})
sonar_range = 760.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campa
```

### FAILED: tests.test_custom_level :: test_level_eight_echo_surfaces_and_current_corridors_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_eight_echo_surfaces_and_current_corridors_import() -> None:
        document = from_campaign_level(create_campaign_level(8))
        assert len(document["echo_surfaces"]) == 3
        assert document["sonar_range"] == 820.0
        assert len(document["current_zones"]) == 3
        assert document["current_zones"][0]["requires"] == [{"id": "basalt-baffle-a", "state": 1}]
        level = to_campaign_level(loads_level(dumps_level(document)))
>       game = Game(custom_level=level)

tests/test_custom_level.py:1987: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacfc3e0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-cha...erial': 'hollow', 'w': 140.0, ...}, {'h': 145.0, 'id': 'regulator-stone-return', 'material': 'stone', 'w': 100.0, ...})
sonar_range = 820.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 110.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': -120.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 135.0, 'flow_y': 0.0, 'h': 180.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_
```

### FAILED: tests.test_custom_level :: test_custom_light_network_updates_receivers_and_respects_movable_obstacles

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_light_network_updates_receivers_and_respects_movable_obstacles() -> None:
        network = {
            "maxBounces": 2,
            "maxSegments": 16,
            "sources": [{
                "id": "test-lantern", "x": 20.0, "y": 50.0,
                "direction": [1.0, 0.0], "maxDistance": 300.0,
                "color": "#9feaff", "harmful": True, "hazardWidth": 14.0,
            }],
            "mirrors": [],
            "receivers": [{"id": "test-receiver", "x": 200.0, "y": 50.0, "radius": 12.0}],
            "obstacles": [],
        }
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [{"id": "test-receiver", "state": True}]},
            devices=[{"id": "test-receiver", "x": 200.0, "y": 50.0, "initial_state": False}],
            light_network=network,
        )

tests/test_custom_level.py:2094: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce001370>, objective = {'required_states': [{'id': 'test-receiver', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'test-receiver', 'initial_state': False, 'x': 200.0, 'y': 50.0}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 2, 'maxSegments': 16, 'mirrors': [], 'obstacles': [], ...}, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        se
```

### FAILED: tests.test_custom_level :: test_game_executes_custom_light_network_against_live_movable_objects

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_game_executes_custom_light_network_against_live_movable_objects() -> None:
        document = sample_level()
        document["objective"] = {
            "type": "complete_devices",
            "required_states": [{"id": "test-receiver", "state": True}],
        }
        document["puzzle_devices"] = [{
            "id": "test-receiver", "label": "Test receiver",
            "x": 200.0, "y": 50.0, "initial_state": False,
        }]
        document["movable_objects"] = [{
            "id": "movable-shield", "x": 150.0, "y": 50.0,
            "w": 20.0, "h": 30.0, "bounds": [150.0, 300.0, 50.0, 50.0],
            "stops": [[150.0, 50.0], [300.0, 50.0]], "snap_radius": 18.0,
        }]
        document["light_network"] = {
            "maxBounces": 2, "maxSegments": 16,
            "sources": [{
                "id": "test-lantern", "x": 20.0, "y": 50.0,
                "direction": [1.0, 0.0], "maxDistance": 300.0,
                "color": "#9feaff", "harmful": True, "hazardWidth": 14.0,
            }],
            "mirrors": [],
            "receivers": [{"id": "test-receiver", "x": 200.0, "y": 50.0, "radius": 12.0}],
            "obstacles": [{"object_id": "movable-shield", "blocksLight": True}],
        }
>       game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
            custom_puzzle_devices=tuple(document["puzzle_devices"]),
        )

tests/test_custom_level.py:2141: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce0027e0>, objective = {'required_states': [{'id': 'test-receiver', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'test-receiver', 'initial_state': False, 'label': 'Test receiver', 'x': 200.0, ...},), movable_object_ids = ('movable-shield',), echo_surfaces = (), sonar_range = 800.0
lig
```

### FAILED: tests.test_custom_level :: test_custom_puzzle_complete_devices_requires_every_declared_state

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_complete_devices_requires_every_declared_state() -> None:
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": 2},
            ]},
            devices=[
                {"id": "switch-a", "x": 100, "y": 100},
                {"id": "switch-b", "x": 200, "y": 100, "initial_state": 1},
            ],
        )

tests/test_custom_level.py:2366: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdfec830>
objective = {'required_states': [{'id': 'switch-a', 'state': True}, {'id': 'switch-b', 'state': 2}], 'type': 'complete_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch-a', 'x': 100, 'y': 100}, {'id': 'switch-b', 'initial_state': 1, 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_ru
```

### FAILED: tests.test_custom_level :: test_complete_devices_objective_completes_after_interaction

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_complete_devices_objective_completes_after_interaction() -> None:
        from types import SimpleNamespace
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [{"id": "switch-a", "state": True}]},
            devices=[{"id": "switch-a", "label": "Switch A", "x": 100, "y": 100}],
        )

tests/test_custom_level.py:2418: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb31a1b0>, objective = {'required_states': [{'id': 'switch-a', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'switch-a', 'label': 'Switch A', 'x': 100, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campa
```

### FAILED: tests.test_custom_level :: test_switchgate_example_starts_with_incomplete_required_device_objective

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_switchgate_example_starts_with_incomplete_required_device_objective() -> None:
        examples = Path(__file__).resolve().parents[1] / "examples"
        document = load_level(examples / "switchgate_reef.orcalevel.json")
        level = to_campaign_level(document)
>       game = Game(custom_level=level, custom_objective=document["objective"])

tests/test_custom_level.py:2452: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e9d00>, objective = {'required_states': [{'id': 'reef-switch', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = ({'id': 'reef-switch', 'initial_state': False, 'interaction_radius': 112, 'label': 'Reef Switch', ...},), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_po
```

### FAILED: tests.test_custom_level :: test_custom_sequence_objective_requires_order_and_completes_in_order

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_sequence_objective_requires_order_and_completes_in_order() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "sequence_devices", "steps": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": True},
            ]},
            devices=[
                {"id": "switch-a", "x": 100, "y": 100},
                {"id": "switch-b", "x": 200, "y": 100},
            ],
        )

tests/test_custom_level.py:2459: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eb950>
objective = {'steps': [{'id': 'switch-a', 'state': True}, {'id': 'switch-b', 'state': True}], 'type': 'sequence_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch-a', 'x': 100, 'y': 100}, {'id': 'switch-b', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.ca
```

### FAILED: tests.test_custom_level :: test_custom_sequence_wrong_step_restarts_and_timeout_resets_progress

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_sequence_wrong_step_restarts_and_timeout_resets_progress() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "sequence_devices", "timeout_seconds": 0.5, "steps": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": True},
            ]},
            devices=[
                {"id": "switch-a", "x": 100, "y": 100},
                {"id": "switch-b", "x": 200, "y": 100},
            ],
        )

tests/test_custom_level.py:2481: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e9430>
objective = {'steps': [{'id': 'switch-a', 'state': True}, {'id': 'switch-b', 'state': True}], 'timeout_seconds': 0.5, 'type': 'sequence_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch-a', 'x': 100, 'y': 100}, {'id': 'switch-b', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_pos
```

### FAILED: tests.test_custom_level :: test_custom_sequence_can_restart_from_first_step_after_wrong_order

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_sequence_can_restart_from_first_step_after_wrong_order() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "sequence_devices", "steps": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": True},
            ]},
            devices=[
                {"id": "switch-a", "x": 100, "y": 100},
                {"id": "switch-b", "x": 200, "y": 100},
            ],
        )

tests/test_custom_level.py:2507: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eb170>
objective = {'steps': [{'id': 'switch-a', 'state': True}, {'id': 'switch-b', 'state': True}], 'type': 'sequence_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch-a', 'x': 100, 'y': 100}, {'id': 'switch-b', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.camp
```

### FAILED: tests.test_custom_level :: test_custom_sequence_wrong_device_resets_all_sequence_states

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_sequence_wrong_device_resets_all_sequence_states() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "sequence_devices", "steps": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": True},
            ]},
            devices=[
                {"id": "switch-a", "x": 100, "y": 100},
                {"id": "switch-b", "x": 200, "y": 100},
            ],
        )

tests/test_custom_level.py:2531: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e83b0>
objective = {'steps': [{'id': 'switch-a', 'state': True}, {'id': 'switch-b', 'state': True}], 'type': 'sequence_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch-a', 'x': 100, 'y': 100}, {'id': 'switch-b', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_r
```

### FAILED: tests.test_custom_level :: test_puzzle_device_timed_transition_changes_state_after_delay

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_puzzle_device_timed_transition_changes_state_after_delay() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [{"id": "gate", "state": True}]},
            devices=[{
                "id": "gate", "label": "Gate", "x": 100, "y": 100,
                "transitions": [{"from_state": True, "to_state": False, "after_seconds": 2.0}],
            }],
        )

tests/test_custom_level.py:2595: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce02d100>, objective = {'required_states': [{'id': 'gate', 'state': True}], 'type': 'complete_devices'}, collectibles = ()
enemy_count = 0, devices = [{'id': 'gate', 'label': 'Gate', 'transitions': [{'after_seconds': 2.0, 'from_state': True, 'to_state': False}], 'x': 100, ...}], movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_run
```

### FAILED: tests.test_custom_level :: test_puzzle_device_timed_transition_can_chain_and_rearm

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_puzzle_device_timed_transition_can_chain_and_rearm() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit"},
            devices=[{
                "id": "lamp", "label": "Lamp", "x": 100, "y": 100,
                "transitions": [
                    {"from_state": True, "to_state": False, "after_seconds": 1.0},
                    {"from_state": False, "to_state": True, "after_seconds": 3.0},
                ],
            }],
        )

tests/test_custom_level.py:2615: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd9df0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = [{'id': 'lamp', 'label': 'Lamp', 'transitions': [{'after_seconds': 1.0, 'from_state': True, 'to_state': False}, {'after_seconds': 3.0, 'from_state': False, 'to_state': True}], 'x': 100, ...}]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaig
```

### FAILED: tests.test_custom_level :: test_complete_sequence_alias_uses_ordered_states_and_deadline

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_complete_sequence_alias_uses_ordered_states_and_deadline() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_sequence", "timeout_seconds": 0.5, "steps": [
                {"id": "first", "state": True}, {"id": "second", "state": True},
            ]},
            devices=[
                {"id": "first", "x": 100, "y": 100},
                {"id": "second", "x": 200, "y": 100},
            ],
        )

tests/test_custom_level.py:2675: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd9700>
objective = {'steps': [{'id': 'first', 'state': True}, {'id': 'second', 'state': True}], 'timeout_seconds': 0.5, 'type': 'complete_sequence'}, collectibles = (), enemy_count = 0
devices = [{'id': 'first', 'x': 100, 'y': 100}, {'id': 'second', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(
```

### FAILED: tests.test_custom_level :: test_timed_device_transition_can_complete_the_next_sequence_step

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_timed_device_transition_can_complete_the_next_sequence_step() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_sequence", "steps": [
                {"id": "gate", "state": True}, {"id": "gate", "state": False},
            ]},
            devices=[{
                "id": "gate", "x": 100, "y": 100, "initial_state": False,
                "transitions": [{"from_state": True, "to_state": False, "after_seconds": 0.5}],
            }],
        )

tests/test_custom_level.py:2701: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eb9e0>
objective = {'steps': [{'id': 'gate', 'state': True}, {'id': 'gate', 'state': False}], 'type': 'complete_sequence'}, collectibles = (), enemy_count = 0
devices = [{'id': 'gate', 'initial_state': False, 'transitions': [{'after_seconds': 0.5, 'from_state': True, 'to_state': False}], 'x': 100, ...}], movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_ro
```

### FAILED: tests.test_custom_level :: test_custom_boss_station_limits_vulnerability_to_window_and_cooldown

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_boss_station_limits_vulnerability_to_window_and_cooldown() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "defeat_boss", "boss_station": {
                "device_id": "station", "active_state": True,
                "window_seconds": 2.0, "cooldown_seconds": 3.0,
            }},
            devices=[{"id": "station", "x": 100, "y": 100}],
        )

tests/test_custom_level.py:2721: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e81a0>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 3.0, 'device_id': 'station', 'window_seconds': 2.0}, 'type': 'defeat_boss'}, collectibles = (), enemy_count = 0
devices = [{'id': 'station', 'x': 100, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = ()
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.c
```

### FAILED: tests.test_custom_level :: test_custom_shade_replay_only_activates_configured_nearby_devices

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_shade_replay_only_activates_configured_nearby_devices() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [{"id": "sigil", "state": True}],
             "shade": {"interactions": ["sigil"]}},
            devices=[{"id": "sigil", "label": "Memory sigil", "x": 120, "y": 120}],
        )

tests/test_custom_level.py:2785: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacda300>
objective = {'required_states': [{'id': 'sigil', 'state': True}], 'shade': {'interactions': ['sigil']}, 'type': 'complete_devices'}, collectibles = (), enemy_count = 0
devices = [{'id': 'sigil', 'label': 'Memory sigil', 'x': 120, 'y': 120}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_w
```

### FAILED: tests.test_custom_level :: test_custom_shade_replay_checks_device_requirements_and_range

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_shade_replay_checks_device_requirements_and_range() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "shade": {"interactions": ["cache"]}},
            devices=[
                {"id": "switch", "label": "Switch", "x": 100, "y": 100},
                {"id": "cache", "label": "Cache", "x": 400, "y": 100,
                 "requires": [{"id": "switch", "state": True}]},
            ],
        )

tests/test_custom_level.py:2799: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf9bdd0>, objective = {'shade': {'interactions': ['cache']}, 'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = [{'id': 'switch', 'label': 'Switch', 'x': 100, 'y': 100}, {'id': 'cache', 'label': 'Cache', 'requires': [{'id': 'switch', 'state': True}], 'x': 400, ...}], movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "w
```

### FAILED: tests.test_custom_level :: test_custom_shade_plate_occupancy_uses_only_playback_actors

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_shade_plate_occupancy_uses_only_playback_actors() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "shade": {"plates": [{
                "device_id": "plate", "x": 100, "y": 100, "w": 80, "h": 40,
            }]}},
            devices=[{"id": "plate", "label": "Memory plate", "x": 140, "y": 120}],
        )

tests/test_custom_level.py:2818: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eab10>
objective = {'shade': {'plates': [{'device_id': 'plate', 'h': 40, 'w': 80, 'x': 100, ...}]}, 'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = [{'id': 'plate', 'label': 'Memory plate', 'x': 140, 'y': 120}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0])
```

### FAILED: tests.test_custom_level :: test_custom_companion_cycles_modes_and_holds_its_wait_position

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_cycles_modes_and_holds_its_wait_position() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "companion": {
                "enabled": True, "start": {"x": 100, "y": 100},
                "bounds": [0, 500, 0, 300], "command_radius": 80,
            }},
        )

tests/test_custom_level.py:2892: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf9aab0>
objective = {'companion': {'bounds': [0, 500, 0, 300], 'command_radius': 80, 'enabled': True, 'start': {'x': 100, 'y': 100}}, 'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
        elif self.campaign_runtime.get("kind") 
```

### FAILED: tests.test_custom_level :: test_custom_companion_assist_completes_its_configured_device_task

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_assist_completes_its_configured_device_task() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices",
             "required_states": [{"id": "root-gate", "state": True}],
             "companion": {
                 "enabled": True, "start": {"x": 100, "y": 100},
                 "bounds": [0, 500, 0, 300], "command_radius": 80,
                 "speed": 200, "task_range": 12,
                 "task": {"x": 200, "y": 100, "device_id": "root-gate",
                          "state": True, "hint": "The companion opens the root gate."},
             }},
            devices=[{"id": "root-gate", "x": 200, "y": 100}],
        )

tests/test_custom_level.py:2913: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacdb050>
objective = {'companion': {'bounds': [0, 500, 0, 300], 'command_radius': 80, 'enabled': True, 'speed': 200, ...}, 'required_states': [{'id': 'root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'root-gate', 'x': 200, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_r
```

### FAILED: tests.test_custom_level :: test_custom_companion_is_opt_in_and_does_not_change_default_puzzles

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_is_opt_in_and_does_not_change_default_puzzles() -> None:
>       puzzle = CustomLevelPuzzle({"type": "reach_exit"})

tests/test_custom_level.py:2940: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf99e80>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
        elif self.campaign_runtime.get("kind") == "ragnarok_sanctum":
            self.campaign_positions = {"anchor": float(self.campaign_runtime["anchor_start"][0])}
        self.campaign_object_positions = {
            str(root["id"]): [float(root["start"][0]), float(root["start"][1])]
>           for root in self.campaign_root_obj
```

### FAILED: tests.test_custom_level :: test_custom_companion_task_respects_device_prerequisites

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_task_respects_device_prerequisites() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices",
             "required_states": [{"id": "root-gate", "state": True}],
             "companion": {
                 "enabled": True, "start": {"x": 100, "y": 100},
                 "bounds": [0, 500, 0, 300], "command_radius": 118,
                 "speed": 200, "task_range": 12,
                 "task": {"x": 200, "y": 100, "device_id": "root-gate",
                          "state": True},
             }},
            devices=[
                {"id": "root-key", "x": 50, "y": 100},
                {"id": "root-gate", "x": 200, "y": 100,
                 "requires": [{"id": "root-key", "state": True}]},
            ],
        )

tests/test_custom_level.py:2950: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf9bda0>
objective = {'companion': {'bounds': [0, 500, 0, 300], 'command_radius': 118, 'enabled': True, 'speed': 200, ...}, 'required_states': [{'id': 'root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'root-key', 'x': 50, 'y': 100}, {'id': 'root-gate', 'requires': [{'id': 'root-key', 'state': True}], 'x': 200, 'y': 100}]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_play
```

### FAILED: tests.test_custom_level :: test_custom_companion_follows_the_diver_who_issued_the_command

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_follows_the_diver_who_issued_the_command() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "companion": {
                "enabled": True, "start": {"x": 200, "y": 100},
                "bounds": [0, 1000, 0, 300], "command_radius": 118,
                "speed": 200, "follow_distance": 98,
            }},
        )

tests/test_custom_level.py:2992: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce025040>
objective = {'companion': {'bounds': [0, 1000, 0, 300], 'command_radius': 118, 'enabled': True, 'follow_distance': 98, ...}, 'type': 'reach_exit'}, collectibles = (), enemy_count = 0
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
       
```

### FAILED: tests.test_custom_level :: test_custom_companion_occupancy_plate_activates_and_releases

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_occupancy_plate_activates_and_releases() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices",
             "required_states": [{"id": "companion-plate", "state": True}],
             "companion": {
                 "enabled": True, "start": {"x": 100, "y": 100},
                 "bounds": [0, 500, 0, 300],
                 "plates": [{
                     "device_id": "companion-plate",
                     "x": 80, "y": 85, "w": 40, "h": 30,
                     "active_state": True, "inactive_state": False,
                 }],
             }},
            devices=[{"id": "companion-plate", "x": 100, "y": 100}],
        )

tests/test_custom_level.py:3020: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf9aa20>
objective = {'companion': {'bounds': [0, 500, 0, 300], 'enabled': True, 'plates': [{'active_state': True, 'device_id': 'companion-...art': {'x': 100, 'y': 100}}, 'required_states': [{'id': 'companion-plate', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'companion-plate', 'x': 100, 'y': 100}], movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
      
```

### FAILED: tests.test_custom_level :: test_custom_companion_occupancy_plate_ignores_unknown_devices

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_occupancy_plate_ignores_unknown_devices() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "companion": {
                "enabled": True, "start": {"x": 100, "y": 100},
                "plates": [{"device_id": "missing", "x": 80, "y": 80, "w": 40, "h": 40}],
            }},
        )

tests/test_custom_level.py:3055: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e8290>
objective = {'companion': {'enabled': True, 'plates': [{'device_id': 'missing', 'h': 40, 'w': 40, 'x': 80, ...}], 'start': {'x': 100, 'y': 100}}, 'type': 'reach_exit'}, collectibles = ()
enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
     
```

### FAILED: tests.test_custom_level :: test_custom_companion_task_feedback_is_shown_in_game_loop

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_task_feedback_is_shown_in_game_loop() -> None:
        objective = {
            "type": "reach_exit",
            "companion": {
                "enabled": True, "start": {"x": 100, "y": 100},
                "bounds": [0, 1000, 0, 500], "task_range": 20,
                "task": {
                    "x": 100, "y": 100, "device_id": "companion-signal",
                    "state": True, "hint": "The companion has opened the signal gate.",
                },
            },
        }
>       game = _custom_companion_game(objective)

tests/test_custom_level.py:3157: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacdb410>
objective = {'companion': {'bounds': [0, 1000, 0, 500], 'enabled': True, 'start': {'x': 100, 'y': 100}, 'task': {'device_id': 'com...ignal', 'hint': 'The companion has opened the signal gate.', 'state': True, 'x': 100, ...}, ...}, 'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstanc
```

### FAILED: tests.test_custom_level :: test_custom_companion_completion_uses_custom_objective_message

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_companion_completion_uses_custom_objective_message() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "companion": {
                "enabled": True, "start": {"x": 100, "y": 100},
                "bounds": [0, 1000, 0, 500], "task_range": 20,
                "task": {
                    "x": 100, "y": 100, "device_id": "companion-signal",
                    "state": True,
                },
            },
        }
>       game = _custom_companion_game(objective)

tests/test_custom_level.py:3180: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca7740>
objective = {'companion': {'bounds': [0, 1000, 0, 500], 'enabled': True, 'start': {'x': 100, 'y': 100}, 'task': {'device_id': 'com... 'x': 100, 'y': 100}, ...}, 'required_states': [{'id': 'companion-signal', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_ru
```

### FAILED: tests.test_custom_level :: test_coop_partner_completes_shared_custom_devices_with_custom_feedback

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_coop_partner_completes_shared_custom_devices_with_custom_feedback() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3196: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd9100>, objective = {'required_states': [{'id': 'companion-signal', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_expos
```

### FAILED: tests.test_custom_level :: test_coop_game_loop_recovers_companion_beside_partner_owner

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_coop_game_loop_recovers_companion_beside_partner_owner() -> None:
        objective = {
            "type": "reach_exit",
            "companion": {
                "enabled": True,
                "start": {"x": 100, "y": 100},
                "bounds": [0, 4700, 0, 500],
                "command_radius": 118,
                "follow_distance": 98,
                "recover_distance": 200,
                "speed": 195,
            },
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3223: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce025430>
objective = {'companion': {'bounds': [0, 4700, 0, 500], 'command_radius': 118, 'enabled': True, 'follow_distance': 98, ...}, 'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isins
```

### FAILED: tests.test_custom_level :: test_custom_diver_plates_use_either_live_diver_and_release_when_empty

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_diver_plates_use_either_live_diver_and_release_when_empty() -> None:
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices",
             "required_states": [{"id": "p1-plate", "state": True}, {"id": "p2-plate", "state": True}],
             "diver_plates": [
                 {"device_id": "p1-plate", "x": 80, "y": 80, "w": 60, "h": 60},
                 {"device_id": "p2-plate", "x": 380, "y": 80, "w": 60, "h": 60},
             ]},
            devices=[
                {"id": "p1-plate", "x": 110, "y": 110},
                {"id": "p2-plate", "x": 410, "y": 110},
            ],
        )

tests/test_custom_level.py:3245: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca77a0>
objective = {'diver_plates': [{'device_id': 'p1-plate', 'h': 60, 'w': 60, 'x': 80, ...}, {'device_id': 'p2-plate', 'h': 60, 'w': 6... 'required_states': [{'id': 'p1-plate', 'state': True}, {'id': 'p2-plate', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0, devices = [{'id': 'p1-plate', 'x': 110, 'y': 110}, {'id': 'p2-plate', 'x': 410, 'y': 110}], movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_sec
```

### FAILED: tests.test_custom_level :: test_custom_coop_game_loop_updates_live_diver_occupancy_plates

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_coop_game_loop_updates_live_diver_occupancy_plates() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "diver_plates": [{
                "device_id": "companion-signal", "x": 80, "y": 80, "w": 60, "h": 60,
            }],
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3279: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca67b0>
objective = {'diver_plates': [{'device_id': 'companion-signal', 'h': 60, 'w': 60, 'x': 80, ...}], 'required_states': [{'id': 'companion-signal', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost
```

### FAILED: tests.test_custom_level :: test_custom_coop_puzzle_reset_restores_shared_runtime_state

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_coop_puzzle_reset_restores_shared_runtime_state() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "gate", "state": True}],
            "companion": {"enabled": True, "start": {"x": 210, "y": 260}},
            "diver_plates": [{
                "device_id": "plate", "x": 100, "y": 100, "w": 60, "h": 40,
                "active_state": True, "inactive_state": False,
            }],
        }
        devices = (
            {"id": "gate", "x": 300, "y": 200, "initial_state": False,
             "transitions": [{"from_state": True, "to_state": False, "after_seconds": 4}]},
            {"id": "plate", "x": 130, "y": 120, "initial_state": False},
        )
>       puzzle = CustomLevelPuzzle(objective, devices=devices, enemy_count=2)

tests/test_custom_level.py:3336: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce014140>
objective = {'companion': {'enabled': True, 'start': {'x': 210, 'y': 260}}, 'diver_plates': [{'active_state': True, 'device_id': '...h': 40, 'inactive_state': False, ...}], 'required_states': [{'id': 'gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 2
devices = ({'id': 'gate', 'initial_state': False, 'transitions': [{'after_seconds': 4, 'from_state': True, 'to_state': False}], 'x': 300, ...}, {'id': 'plate', 'initial_state': False, 'x': 130, 'y': 120})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict
```

### FAILED: tests.test_custom_level :: test_custom_coop_checkpoint_recovery_resets_shared_puzzle_and_companion

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_coop_checkpoint_recovery_resets_shared_puzzle_and_companion() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "companion": {"enabled": True, "start": {"x": 180, "y": 220}},
            "diver_plates": [{
                "device_id": "companion-signal", "x": 80, "y": 80, "w": 60, "h": 60,
                "active_state": True, "inactive_state": False,
            }],
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3386: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd8ad0>
objective = {'companion': {'enabled': True, 'start': {'x': 180, 'y': 220}}, 'diver_plates': [{'active_state': True, 'device_id': '...ctive_state': False, ...}], 'required_states': [{'id': 'companion-signal', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'companion-signal', 'initial_state': False, 'label': 'Companion signal', 'x': 100, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinsta
```

### FAILED: tests.test_custom_level :: test_custom_coop_checkpoint_recovery_resets_movable_objects

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_coop_checkpoint_recovery_resets_movable_objects() -> None:
        data = sample_level()
        data["movable_objects"] = [{
            "id": "iron-relic", "x": 420, "y": 360, "w": 64, "h": 52,
            "bounds": [300, 620, 300, 430], "stops": [[420, 360], [560, 360]],
            "field_response_tags": ["magnetic"],
        }]
        data["objective"] = {"type": "reach_exit"}
>       game = Game(custom_level=to_campaign_level(data), custom_objective=data["objective"], coop=True)

tests/test_custom_level.py:3421: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce015d00>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = ('iron-relic',), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_co
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 13

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )

tests/test_custom_level.py:3442: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca4770>
objective = {'required_states': [{'id': 'shore-mirror', 'state': 1}, {'id': 'blue-mirror', 'state': 3}, {'id': 'hidden-frost-recei...: 2}, {'id': 'shore-prism', 'state': True}, {'id': 'shore-ice-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-13-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2030.0, y=465.0, power_up=None), Collectible(id='badge-13', kind='badge', x=2305.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden': Fa...l_state': False, ...}, {'external': False, 'hidden': False, 'id': 'shore-ice-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 4, 'maxSegments': 24, 'mirrors': [{'deviceId': 'shore-mirror', 'normals': [[1.0, 0.0], [-0.107, 0.994]]...irror', 'normals': [[1.0, 0.0], [1.0, 0.0], [-0.056, 0.998]], 'radius': 28.0, 'x': 3980.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, 
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[18]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 18

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )

tests/test_custom_level.py:3442: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb3067b0>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 1.3, 'device_id': 'hadal-sovereign-station', 'hint': 'PRES...ate': True}, {'id': 'light-coil', 'state': 3}, {'id': 'intake-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-18-1', kind='powerup', x=700.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2180.0, y=465.0, power_up=None), Collectible(id='badge-18', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'intake-valve', 'initial_state': False, ...}, {'external': False, 'hidden'...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'intake-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), preda
```

### FAILED: tests.test_custom_level :: test_custom_surface_profile_drives_surface_and_breath_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_surface_profile_drives_surface_and_breath_runtime() -> None:
        from orca_game.controls import InputState
        from orca_game.models import Player
    
        document = sample_level()
        document["surface_profile"] = {
            "waterline_y": 220.0,
            "holes": [{
                "id": "custom-air-opening",
                "x": 100.0, "y": 220.0, "w": 190.0, "h": 180.0,
            }],
        }
        restored = loads_level(dumps_level(document))
>       game = Game(custom_level=to_campaign_level(restored))

tests/test_custom_level.py:3505: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce014b90>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remain
```

### FAILED: tests.test_custom_level :: test_rw6_campaign_surface_profile_matches_imported_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_rw6_campaign_surface_profile_matches_imported_custom_runtime() -> None:
        from orca_game.controls import InputState
        from orca_game.models import Player
    
        campaign = Game(level_number=13)
        document = from_campaign_level(create_campaign_level(13))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )

tests/test_custom_level.py:3723: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf2ac90>
objective = {'required_states': [{'id': 'shore-mirror', 'state': 1}, {'id': 'blue-mirror', 'state': 3}, {'id': 'hidden-frost-recei...: 2}, {'id': 'shore-prism', 'state': True}, {'id': 'shore-ice-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-13-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2030.0, y=465.0, power_up=None), Collectible(id='badge-13', kind='badge', x=2305.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden': Fa...l_state': False, ...}, {'external': False, 'hidden': False, 'id': 'shore-ice-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 4, 'maxSegments': 24, 'mirrors': [{'deviceId': 'shore-mirror', 'normals': [[1.0, 0.0], [-0.107, 0.994]]...irror', 'normals': [[1.0, 0.0], [1.0, 0.0], [-0.056, 0.998]], 'radius': 28.0, 'x': 3980.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object
```

### FAILED: tests.test_custom_level :: test_level_five_archive_current_lanes_match_campaign_after_import_round_trip

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_five_archive_current_lanes_match_campaign_after_import_round_trip() -> None:
        document = from_campaign_level(create_campaign_level(5))
        assert [zone["id"] for zone in document["current_zones"]] == [
            "archive-reservoir-current",
            "archive-west-sluice-current",
            "archive-east-waterwheel-current",
            "archive-east-exit-current",
        ]
        restored = loads_level(dumps_level(document))
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    
        campaign = Game(level_number=5)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:3797: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf2a0f0>
objective = {'required_states': [{'id': 'reservoir-gate', 'state': True}, {'id': 'west-current-gate', 'state': True}, {'id': 'arch...hive-magnetic-cradle', 'state': True}, {'id': 'east-waterwheel-gate', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-5-1', kind='powerup', x=900.0, y=365.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1900.0, y=465.0, power_up=None), Collectible(id='badge-5', kind='badge', x=2025.0, y=360.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'reservoir-gate', 'initial_state': False, ...}, {'external': False, 'hidde..._state': 0, ...}, {'external': False, 'hidden': False, 'id': 'east-waterwheel-gate', 'initial_state': False, ...}, ...)
movable_object_ids = ('archive-iron-relic',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': -130.0, 'flow_y': 0... 'flow_x': 145.0, 'flow_y': 
```

### FAILED: tests.test_custom_level :: test_custom_current_zones_support_campaign_overlap_exclusions_and_gates

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_current_zones_support_campaign_overlap_exclusions_and_gates() -> None:
        document = sample_level()
        document["puzzle_devices"] = [
            {"id": "current-switch", "label": "Current switch", "x": 400, "y": 250,
             "initial_state": True},
        ]
        document["current_zones"] = [
            {
                "id": "overlap-current", "x": 200, "y": 180, "w": 180, "h": 120,
                "flow_x": 125.0, "flow_y": -8.0, "mode": "overlap",
                "surf_multiplier": 1.3, "requires": [{"id": "current-switch", "state": True}],
                "exclusions": [[260, 210, 45, 50]],
            },
        ]
>       game = Game(custom_level=to_campaign_level(document))

tests/test_custom_level.py:3839: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eab70>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'current-switch', 'initial_state': True, 'label': 'Current switch', 'x': 400, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (), current_zones = ({'exclusions': [[260, 210, 45, 50]], 'flow_x': 125.0, 'flow_y': -8.0, 'h': 120, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = di
```

### FAILED: tests.test_custom_level :: test_campaign_echo_surface_families_import_and_execute_sonar[7-5]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 7, expected_count = 5

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(7, 5), (8, 3), (9, 3), (19, 4)],
    )
    def test_campaign_echo_surface_families_import_and_execute_sonar(
        number: int, expected_count: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["echo_surfaces"]) == expected_count
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3870: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e9850>
objective = {'acoustic_memory': {'bounds': {'h': 230.0, 'w': 660.0, 'x': 2050.0, 'y': 200.0}, 'console': {'radius': 120.0, 'x': 23...te': True}, {'id': 'vault-beacon', 'state': True}, {'id': 'resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'material': 'hollow', 'w': 120.0, ...})
sonar_range = 760.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp
```

### FAILED: tests.test_custom_level :: test_campaign_echo_surface_families_import_and_execute_sonar[8-3]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 8, expected_count = 3

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(7, 5), (8, 3), (9, 3), (19, 4)],
    )
    def test_campaign_echo_surface_families_import_and_execute_sonar(
        number: int, expected_count: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["echo_surfaces"]) == expected_count
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3870: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb3051c0>
objective = {'required_states': [{'id': 'basalt-baffle-a', 'state': 1}, {'id': 'basalt-baffle-b', 'state': 3}, {'id': 'crystal-regulator', 'state': True}, {'id': 'rift-vent', 'state': 2}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-cha...erial': 'hollow', 'w': 140.0, ...}, {'h': 145.0, 'id': 'regulator-stone-return', 'material': 'stone', 'w': 100.0, ...})
sonar_range = 820.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 110.0, 'flow_y'
```

### FAILED: tests.test_custom_level :: test_campaign_echo_surface_families_import_and_execute_sonar[9-3]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 9, expected_count = 3

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(7, 5), (8, 3), (9, 3), (19, 4)],
    )
    def test_campaign_echo_surface_families_import_and_execute_sonar(
        number: int, expected_count: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["echo_surfaces"]) == expected_count
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3870: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad7b5c0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp
```

### FAILED: tests.test_custom_level :: test_campaign_echo_surface_families_import_and_execute_sonar[19-4]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 19, expected_count = 4

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(7, 5), (8, 3), (9, 3), (19, 4)],
    )
    def test_campaign_echo_surface_families_import_and_execute_sonar(
        number: int, expected_count: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["echo_surfaces"]) == expected_count
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3870: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2e9850>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'dev
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[1]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 1

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3917: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf99af0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr... 'state': True}, {'id': 'reef-anemone', 'state': True}, {'id': 'gate-bud', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2200.0, y=415.0, power_up=None), Collectible(id='badge-1', kind='badge', x=2740.0, y=378.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'outer-bud', 'initial_state': False, ...}, {'external': False, 'hidden': F...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'reef-anemone', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 82.0, 'flow_y': -18.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 62.0, 'flow_y': 24...'flow_x': 88.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 66.0, 'flow_y': 24.0, 'h': 190.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_ob
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[3]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 3

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3917: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf28d10>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr...te': True}, {'id': 'deep-echo-shell', 'state': True}, {'id': 'root-heart', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-3-1', kind='powerup', x=680.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2168.0, y=465.0, power_up=None), Collectible(id='badge-3', kind='badge', x=2355.0, y=391.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-heart', 'initial_state': False, ...}, {'external': False, 'hidden': ...', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-heart', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -12.0, 'h': 170.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), preda
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[9]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 9

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3917: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb307110>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_ob
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[21]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 21

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3917: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf2ab40>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fie
```

### FAILED: tests.test_custom_level :: test_level_nineteen_shade_configuration_imports_into_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_nineteen_shade_configuration_imports_into_custom_runtime() -> None:
        document = from_campaign_level(create_campaign_level(19))
        shade = document["objective"]["shade"]
        assert shade["interactions"] == ["shade-memory-sigil"]
        assert shade["plates"] == [{
            "device_id": "shade-memory-plate",
            "x": 1320.0, "y": 355.0, "w": 116.0, "h": 48.0,
            "active_state": True, "inactive_state": False,
        }]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3951: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eb0b0>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[19-fjord-gravity-field]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 19, field_id = 'fjord-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["gravity_fields"]) == 1
        field = document["gravity_fields"][0]
        assert field["id"] == field_id
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3976: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad7a900>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 1
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[20-world-tree-gravity-field]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 20, field_id = 'world-tree-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["gravity_fields"]) == 1
        field = document["gravity_fields"][0]
        assert field["id"] == field_id
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3976: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf98d10>
objective = {'campaign_runtime': {'east_weight_gate': [{'id': 'root-current-valve', 'state': True}, {'id': 'hidden-root-rune-b', '...: 'yggdrasil-repel-anchor', 'state': 2}, {'id': 'hidden-root-rune-a', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-20-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-20-5', kind='checkpoint', x=2070.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-root-weight', 'initial_state': 0, ...}, {'external': False, 'hidden'...ial_state': 0, ...}, {'external': False, 'hidden': True, 'id': 'hidden-root-rune-a', 'initial_state': False, ...}, ...)
movable_object_ids = ('west-root-weight', 'east-root-weight'), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 1
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[21-ragnarok-gravity-field]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 21, field_id = 'ragnarok-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["gravity_fields"]) == 1
        field = document["gravity_fields"][0]
        assert field["id"] == field_id
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3976: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2ea870>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 
```

### FAILED: tests.test_custom_level :: test_campaign_level_fourteen_floes_import_as_live_custom_platforms

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_campaign_level_fourteen_floes_import_as_live_custom_platforms() -> None:
        document = from_campaign_level(create_campaign_level(14))
        assert [item["id"] for item in document["moving_platforms"]] == [
            "west-floe", "middle-floe", "east-floe",
        ]
        west = document["moving_platforms"][0]
        assert west["x"] == pytest.approx(900.0)
        assert west["target_x"] == pytest.approx(1220.0)
        assert west["mooring_device"] == "west-mooring"
        assert west["water"]["valve_device"] == "west-current-valve"
        assert west["current"]["device_id"] == "west-current-valve"
    
        restored = loads_level(dumps_level(document))
        assert restored["moving_platforms"] == document["moving_platforms"]
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4020: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb338da0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = 
```

### FAILED: tests.test_custom_level :: test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
        assert {field["id"] for field in document["ecosystem_fields"]} == {
            "garden-cache-school-attractor", "garden-flee-lamp-field",
        }
        shell = next(item for item in document["movable_objects"] if item["id"] == "garden-shell-weight")
        assert shell["stops"] == [[2870, 430], [2970, 430], [3070, 430]]
        assert document["objective"]["school"]["route"][0] == {
            "x": 700.0, "y": 390.0, "device_id": "blue-anemone", "state": True,
        }
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4058: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf29b80>
objective = {'required_states': [{'id': 'blue-anemone', 'state': True}, {'id': 'crosscurrent-anemone', 'state': True}, {'id': 'hol...ags': ['attractible', 'repellible', 'lureable', 'flee_light'], 'follow_seconds': 8.0, ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-2-1', kind='powerup', x=960.0, y=270.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1828.0, y=465.0, power_up=None), Collectible(id='badge-2', kind='badge', x=2020.0, y=384.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'blue-anemone', 'initial_state': False, ...}, {'external': False, 'hidden'...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'garden-lantern', 'initial_state': False, ...}, ...)
movable_object_ids = ('garden-shell-weight',), echo_surfaces = (), sonar_range = 800.0, light_network = None

```

### FAILED: tests.test_custom_level :: test_level_eleven_school_and_companion_share_gated_obstacle_aware_current

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_eleven_school_and_companion_share_gated_obstacle_aware_current() -> None:
        document = from_campaign_level(create_campaign_level(11))
        school = document["objective"]["school"]
        assert school["entity_current"]["device_id"] == "crosswind-fan"
        assert len(school["entity_current"]["members"]) == 2
        assert document["objective"]["companion"]["task"]["prerequisites"]
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4090: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2eb4d0>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 125.0, 'flow_y': 0.0, 'h': 190.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=
```

### FAILED: tests.test_custom_level :: test_level_twelve_companion_import_targets_authored_root_switch

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_twelve_companion_import_targets_authored_root_switch() -> None:
        document = from_campaign_level(create_campaign_level(12))
        companion = document["objective"]["companion"]
        assert companion["task"] == {
            "x": 3040.0, "y": 330.0, "device_id": "root-current-switch", "state": True,
        }
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4124: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf981d0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'KELP GUARDIAN ROOT HEART EXPOSED — FIRE!', 'requires_complete': Tr...e}, {'id': 'spore-pillar-b', 'state': True}, {'id': 'spore-pillar-c', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-12-1', kind='powerup', x=652.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2200.0, y=465.0, power_up=None), Collectible(id='badge-12', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-valve', 'initial_state': False, ...}, {'external': False, 'hidden': ...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'spore-pillar-c', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': -8.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 68.0, 'flow_y': 0.0, 'h': 125.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fie
```

### FAILED: tests.test_custom_level :: test_level_ten_kelp_fields_import_growth_entangle_and_gate_geometry

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_ten_kelp_fields_import_growth_entangle_and_gate_geometry() -> None:
        document = from_campaign_level(create_campaign_level(10))
        assert {field["id"] for field in document["kelp_fields"]} == {
            "fan-root-gate", "side-root-tangle",
        }
        gate = next(field for field in document["kelp_fields"] if field["id"] == "fan-root-gate")
        assert gate["gate"] == [1640.0, 190.0, 28.0, 270.0]
        assert gate["gate_threshold"] == pytest.approx(0.94)
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
        restored = loads_level(dumps_level(document))
>       game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4188: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbe5f5f0>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_waits_for_authored_root_sequence

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_ten_companion_import_waits_for_authored_root_sequence() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert companion["task"]["prerequisites"] == [
            {"id": "seedling-bud", "state": True},
            {"id": "kelp-fan", "state": 1},
            {"id": "side-root-switch", "state": True},
        ]
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4224: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05fe90>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'fl
```

### FAILED: tests.test_custom_level :: test_campaign_level_one_current_matches_imported_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_campaign_level_one_current_matches_imported_custom_runtime() -> None:
        document = from_campaign_level(create_campaign_level(1))
        zone = document["current_zones"][0]
        campaign = Game(level_number=1)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4284: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd8650>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr... 'state': True}, {'id': 'reef-anemone', 'state': True}, {'id': 'gate-bud', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2200.0, y=415.0, power_up=None), Collectible(id='badge-1', kind='badge', x=2740.0, y=378.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'outer-bud', 'initial_state': False, ...}, {'external': False, 'hidden': F...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'reef-anemone', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 82.0, 'flow_y': -18.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 62.0, 'flow_y': 24...'flow_x': 88.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 66.0, 'flow_y': 24.0, 'h': 190.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=
```

### FAILED: tests.test_custom_level :: test_campaign_level_nine_echo_returns_match_imported_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_campaign_level_nine_echo_returns_match_imported_custom_runtime() -> None:
        document = from_campaign_level(create_campaign_level(9))
        campaign = Game(level_number=9)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4309: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce016300>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | N
```

### FAILED: tests.test_custom_level :: test_campaign_level_nineteen_gravity_matches_imported_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_campaign_level_nineteen_gravity_matches_imported_custom_runtime() -> None:
        document = from_campaign_level(create_campaign_level(19))
        campaign = Game(level_number=19)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4331: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca2ff0>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 26.0, 'x': 4250.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, An
```

### FAILED: tests.test_custom_level :: test_level_seven_acoustic_memory_record_replay_and_reveal_match_campaign

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_seven_acoustic_memory_record_replay_and_reveal_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(7))
        config = document["objective"]["acoustic_memory"]
        assert "memory-cache" in {
            item["id"] for item in document["puzzle_devices"]
        }
        assert config["required_surface_ids"] == [
            "memory-west-stone", "memory-east-hollow",
        ]
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        campaign = Game(level_number=7, coop=True)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
            coop=True,
        )

tests/test_custom_level.py:4364: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca19d0>
objective = {'acoustic_memory': {'bounds': {'h': 230.0, 'w': 660.0, 'x': 2050.0, 'y': 200.0}, 'console': {'radius': 120.0, 'x': 23...te': True}, {'id': 'vault-beacon', 'state': True}, {'id': 'resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'mat
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_is_live_and_completes_its_authored_task

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_ten_companion_import_is_live_and_completes_its_authored_task() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["name"] == "Kelp sprite"
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert {
            item["id"] for item in companion["task"]["prerequisites"]
        } == {"seedling-bud", "kelp-fan", "side-root-switch"}
>       game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4423: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05c260>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'flow_respon
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(21))
        assert len(document["objective"]["diver_plates"]) == 2
        assert document["objective"]["duet"]["min_players"] == 2
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        campaign = Game(level_number=21, coop=True)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
            coop=True,
        )

tests/test_custom_level.py:4449: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca2ff0>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_r
```

### FAILED: tests.test_custom_level :: test_custom_kelp_fields_grow_entangle_and_round_trip

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_kelp_fields_grow_entangle_and_round_trip() -> None:
        document = sample_level()
        document["puzzle_devices"] = [{
            "id": "kelp-controller", "label": "Kelp controller",
            "x": 400, "y": 250, "initial_state": True,
        }]
        document["kelp_fields"] = [{
            "id": "kelp-test", "x": 100.0, "y": 100.0, "w": 120.0, "h": 120.0,
            "initial_growth": 0.0, "growth_rate": 0.65,
            "entangle_strength": 0.8, "flow_response": 0.5,
            "device_id": "kelp-controller", "active_value": True,
            "gate": None, "gate_threshold": 0.94,
        }]
        restored = loads_level(dumps_level(document))
        assert not [
            issue for issue in validate_level(restored) if issue.severity == "error"
        ]
>       game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:4505: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca0d40>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1
devices = ({'id': 'kelp-controller', 'initial_state': True, 'label': 'Kelp controller', 'x': 400, ...},), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ({'active_value': True, 'device_id': 'kelp-controller', 'entangle_strength': 0.8, 'flow_response': 0.5, ...},)
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
    
```

### FAILED: tests.test_custom_level :: test_level_fourteen_floe_physics_matches_imported_custom_runtime

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_fourteen_floe_physics_matches_imported_custom_runtime() -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4604: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca1f40>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.ob
```

### FAILED: tests.test_custom_level :: test_level_nineteen_shade_trace_and_playback_match_custom_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_nineteen_shade_trace_and_playback_match_custom_import() -> None:
        document = from_campaign_level(create_campaign_level(19))
        campaign = Game(level_number=19)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4637: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdfd8aa0>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 26.0, 'x': 4250.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], 
```

### FAILED: tests.test_custom_level :: test_custom_predator_prey_profile_validates_round_trips_and_runs_bounded_lifecycle

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_predator_prey_profile_validates_round_trips_and_runs_bounded_lifecycle() -> None:
        document = sample_level()
        document["predator_prey"] = _custom_predator_prey_profile()
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ], validate_level(document)
    
        restored = loads_level(dumps_level(document))
        assert restored["predator_prey"] == document["predator_prey"]
        campaign_level = to_campaign_level(restored)
        assert campaign_level.predator_prey == document["predator_prey"]
    
>       game = Game(
            custom_level=campaign_level,
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:4744: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca20c0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = {'bounds': [0.0, 0.0, 500.0, 300.0], 'occluders': [], 'puzzle_tags': [], 'recovery_speed': 90.0, ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
  
```

### FAILED: tests.test_custom_level :: test_custom_predator_prey_runtime_advances_from_the_main_game_step

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_predator_prey_runtime_advances_from_the_main_game_step() -> None:
        document = sample_level()
        document["predator_prey"] = _custom_predator_prey_profile()
        level = to_campaign_level(loads_level(dumps_level(document)))
>       game = Game(custom_level=level, custom_objective=document["objective"])

tests/test_custom_level.py:4775: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace4770>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='c1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'),), enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = ()
sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = {'bounds': [0.0, 0.0, 500.0, 300.0], 'occluders': [], 'puzzle_tags': [], 'recovery_speed': 90.0, ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
  
```

### FAILED: tests.test_custom_level :: test_campaign_echo_surfaces_for_levels_nine_and_nineteen_run_after_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_campaign_echo_surfaces_for_levels_nine_and_nineteen_run_after_import() -> None:
        for level_number in (9, 19):
            document = from_campaign_level(create_campaign_level(level_number))
            assert document["echo_surfaces"], f"Level {level_number} lost its authored echo surfaces"
            restored = loads_level(dumps_level(document))
            imported = to_campaign_level(restored)
>           game = Game(custom_level=imported, custom_objective=restored["objective"])

tests/test_custom_level.py:4792: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd63110>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: flo
```

### FAILED: tests.test_custom_level :: test_level_nineteen_shade_plate_switch_and_cache_gates_match_custom_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_nineteen_shade_plate_switch_and_cache_gates_match_custom_import() -> None:
        document = from_campaign_level(create_campaign_level(19))
        campaign = Game(level_number=19)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4870: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdfd8110>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 26.0, 'x': 4250.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[s
```

### FAILED: tests.test_custom_level :: test_level_fourteen_custom_floe_push_and_rotating_rider_match_campaign

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_fourteen_custom_floe_push_and_rotating_rider_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:4934: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd61730>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        s
```

### FAILED: tests.test_custom_level :: test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
        school = document["objective"]["school"]
        assert school["plate"] == {
            "device_id": "garden-ecosystem-plate",
            "cache_device_id": "garden-ecosystem-cache",
            "x": 3650.0, "y": 420.0, "radius": 58.0,
            "hold_seconds": 0.5,
        }
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:4983: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace6e10>
objective = {'required_states': [{'id': 'blue-anemone', 'state': True}, {'id': 'crosscurrent-anemone', 'state': True}, {'id': 'hol...ags': ['attractible', 'repellible', 'lureable', 'flee_light'], 'follow_seconds': 8.0, ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-2-1', kind='powerup', x=960.0, y=270.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1828.0, y=465.0, power_up=None), Collectible(id='badge-2', kind='badge', x=2020.0, y=384.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'blue-anemone', 'initial_state': False, ...}, {'external': False, 'hidden'...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'garden-lantern', 'initial_state': False, ...}, ...)
movable_object_ids = ('garden-shell-weight',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='garden-cache-school-attractor', type='attract', center=(3650.0, 420.0), radius=520, strength=24, fallof...ce_id='garden-flee-lamp', source_value=True, when=None, enabled=True, max_acceleration=52, occlusion='solid_geometry'))
current_zones = ({'exclusions': [], 'flow_x': 170.0, 'flow_y': -9
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[10]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 10

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5041: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace5d30>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'flow_response': 0.8, ...}, {'active_value': True, 'device_id': 'side-root-switch', 'entangle_strength':
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[11]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 11

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5041: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdcfbc50>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 125.0, 'flow_y': 0.0, 'h': 190.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[12]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 12

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5041: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbe5cf80>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'KELP GUARDIAN ROOT HEART EXPOSED — FIRE!', 'requires_complete': Tr...e}, {'id': 'spore-pillar-b', 'state': True}, {'id': 'spore-pillar-c', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-12-1', kind='powerup', x=652.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2200.0, y=465.0, power_up=None), Collectible(id='badge-12', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-valve', 'initial_state': False, ...}, {'external': False, 'hidden': ...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'spore-pillar-c', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': -8.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 68.0, 'flow_y': 0.0, 'h': 125.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, e
```

### FAILED: tests.test_custom_level :: test_level_eleven_living_school_campaign_custom_route_and_device_parity

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_eleven_living_school_campaign_custom_route_and_device_parity() -> None:
        from orca_game.level_eleven import LevelElevenPuzzle
    
        document = from_campaign_level(create_campaign_level(11))
        restored = loads_level(dumps_level(document))
>       custom_game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5173: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbe5d3d0>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 125.0, 'flow_y': 0.0, 'h': 190.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campa
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[left-1.0-west-floe-900.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'west-floe', start_x = 900.0, push_from = 'left', direction = 1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05ffb0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[left-1.0-middle-floe-2200.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'middle-floe', start_x = 2200.0, push_from = 'left', direction = 1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd63d40>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0,
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[left-1.0-east-floe-3500.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'east-floe', start_x = 3500.0, push_from = 'left', direction = 1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbe5cf80>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, '
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[right--1.0-west-floe-900.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'west-floe', start_x = 900.0, push_from = 'right', direction = -1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc55e0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[right--1.0-middle-floe-2200.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'middle-floe', start_x = 2200.0, push_from = 'right', direction = -1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca6de0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.
```

### FAILED: tests.test_custom_level :: test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes[right--1.0-east-floe-3500.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'east-floe', start_x = 3500.0, push_from = 'right', direction = -1.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    @pytest.mark.parametrize(("push_from", "direction"), [("left", 1.0), ("right", -1.0)])
    def test_level_fourteen_all_floes_match_campaign_for_two_sided_diver_pushes(
        floe_id: str, start_x: float, push_from: str, direction: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2ebd10>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0,
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_carries_rider_then_allows_detachment[west-floe-900.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'west-floe', start_x = 900.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_each_floe_carries_rider_then_allows_detachment(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5286: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd60710>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_carries_rider_then_allows_detachment[middle-floe-2200.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'middle-floe', start_x = 2200.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_each_floe_carries_rider_then_allows_detachment(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5286: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacd86e0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), mova
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_carries_rider_then_allows_detachment[east-floe-3500.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'east-floe', start_x = 3500.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_each_floe_carries_rider_then_allows_detachment(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5286: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb305b80>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movabl
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_docks_and_releases_its_valve_gate[west-floe-1220.0-west-current-valve]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'west-floe', target_x = 1220.0, valve_id = 'west-current-valve'

    @pytest.mark.parametrize(
        ("floe_id", "target_x", "valve_id"),
        [
            ("west-floe", 1220.0, "west-current-valve"),
            ("middle-floe", 2520.0, "middle-current-valve"),
            ("east-floe", 3820.0, "east-current-valve"),
        ],
    )
    def test_level_fourteen_each_floe_docks_and_releases_its_valve_gate(
        floe_id: str, target_x: float, valve_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5355: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbca4560>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_docks_and_releases_its_valve_gate[middle-floe-2520.0-middle-current-valve]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'middle-floe', target_x = 2520.0, valve_id = 'middle-current-valve'

    @pytest.mark.parametrize(
        ("floe_id", "target_x", "valve_id"),
        [
            ("west-floe", 1220.0, "west-current-valve"),
            ("middle-floe", 2520.0, "middle-current-valve"),
            ("east-floe", 3820.0, "east-current-valve"),
        ],
    )
    def test_level_fourteen_each_floe_docks_and_releases_its_valve_gate(
        floe_id: str, target_x: float, valve_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5355: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cad79e20>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'fl
```

### FAILED: tests.test_custom_level :: test_level_fourteen_each_floe_docks_and_releases_its_valve_gate[east-floe-3820.0-east-current-valve]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'east-floe', target_x = 3820.0, valve_id = 'east-current-valve'

    @pytest.mark.parametrize(
        ("floe_id", "target_x", "valve_id"),
        [
            ("west-floe", 1220.0, "west-current-valve"),
            ("middle-floe", 2520.0, "middle-current-valve"),
            ("east-floe", 3820.0, "east-current-valve"),
        ],
    )
    def test_level_fourteen_each_floe_docks_and_releases_its_valve_gate(
        floe_id: str, target_x: float, valve_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5355: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05f530>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y
```

### FAILED: tests.test_custom_level :: test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe[west-floe-900.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'west-floe', start_x = 900.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5398: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb3051c0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices
```

### FAILED: tests.test_custom_level :: test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe[middle-floe-2200.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'middle-floe', start_x = 2200.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5398: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caca0ef0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devi
```

### FAILED: tests.test_custom_level :: test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe[east-floe-3500.0]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
floe_id = 'east-floe', start_x = 3500.0

    @pytest.mark.parametrize(
        ("floe_id", "start_x"),
        [("west-floe", 900.0), ("middle-floe", 2200.0), ("east-floe", 3500.0)],
    )
    def test_level_fourteen_fall_recovery_does_not_leave_diver_attached_to_moving_floe(
        floe_id: str, start_x: float,
    ) -> None:
        document = from_campaign_level(create_campaign_level(14))
        campaign = Game(level_number=14)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5398: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce025430>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, device
```

### FAILED: tests.test_custom_level :: test_level_nineteen_coop_shade_traces_replay_sigil_and_hold_plate[player-one-sigil-custom]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
custom_runtime = True, interaction_slot = 0

    @pytest.mark.parametrize("custom_runtime", [False, True], ids=["campaign", "custom"])
    @pytest.mark.parametrize("interaction_slot", [0, 1], ids=["player-one-sigil", "player-two-sigil"])
    def test_level_nineteen_coop_shade_traces_replay_sigil_and_hold_plate(
        custom_runtime: bool, interaction_slot: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(19))
        if custom_runtime:
>           game = Game(
                custom_level=to_campaign_level(loads_level(dumps_level(document))),
                custom_objective=document["objective"],
                coop=True,
            )

tests/test_custom_level.py:5452: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd60290>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 
```

### FAILED: tests.test_custom_level :: test_level_nineteen_coop_shade_traces_replay_sigil_and_hold_plate[player-two-sigil-custom]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
custom_runtime = True, interaction_slot = 1

    @pytest.mark.parametrize("custom_runtime", [False, True], ids=["campaign", "custom"])
    @pytest.mark.parametrize("interaction_slot", [0, 1], ids=["player-one-sigil", "player-two-sigil"])
    def test_level_nineteen_coop_shade_traces_replay_sigil_and_hold_plate(
        custom_runtime: bool, interaction_slot: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(19))
        if custom_runtime:
>           game = Game(
                custom_level=to_campaign_level(loads_level(dumps_level(document))),
                custom_objective=document["objective"],
                coop=True,
            )

tests/test_custom_level.py:5452: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb305610>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[3-coral-warden]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 3, guardian_id = 'coral-warden'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["c
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[6-ruin-colossus]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 6, guardian_id = 'ruin-colossus'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[9-abyss-emperor]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 9, guardian_id = 'abyss-emperor'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[12-kelp-guardian]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 12, guardian_id = 'kelp-guardian'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source[
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[15-ice-leviathan]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 15, guardian_id = 'ice-leviathan'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source[
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[18-hadal-sovereign]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 18, guardian_id = 'hadal-sovereign'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, sourc
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
level_number = 21, guardian_id = 'frost-jotunn'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_level_one_legacy_boss_station_profile_import_round_trips

- Where: `tests.test_custom_level`
- Message: TypeError: 'NoneType' object is not subscriptable

```
def test_level_one_legacy_boss_station_profile_import_round_trips() -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(1))))
        station = document["objective"]["boss_station"]
    
>       assert document["boss"]["id"] == "coral-warden"
E       TypeError: 'NoneType' object is not subscriptable

tests/test_custom_level.py:5682: TypeError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[1]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 1

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caeab110>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr... 'state': True}, {'id': 'reef-anemone', 'state': True}, {'id': 'gate-bud', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2200.0, y=415.0, power_up=None), Collectible(id='badge-1', kind='badge', x=2740.0, y=378.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'outer-bud', 'initial_state': False, ...}, {'external': False, 'hidden': F...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'reef-anemone', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 82.0, 'flow_y': -18.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 62.0, 'flow_y': 24...'flow_x': 88.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 66.0, 'flow_y': 24.0, 'h': 190.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectib
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[2]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 2

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace7c20>
objective = {'required_states': [{'id': 'blue-anemone', 'state': True}, {'id': 'crosscurrent-anemone', 'state': True}, {'id': 'hol...ags': ['attractible', 'repellible', 'lureable', 'flee_light'], 'follow_seconds': 8.0, ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-2-1', kind='powerup', x=960.0, y=270.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1828.0, y=465.0, power_up=None), Collectible(id='badge-2', kind='badge', x=2020.0, y=384.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'blue-anemone', 'initial_state': False, ...}, {'external': False, 'hidden'...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'garden-lantern', 'initial_state': False, ...}, ...)
movable_object_ids = ('garden-shell-weight',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='garden-cache-school-attractor', type='attract', center=(3650.0, 420.0), radius=520, strength=24, fallof...ce_id='garden-flee-lamp', source_value=True, when=None, enabled=True, max_acceleration=52, occlusion='solid_geometry'))
current_zones = ({'exclusions': [], 'flow_x': 170.0, 'flow_y': -90.0, 'h': 140.0, ...},), kelp_field
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[3]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 3

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc7350>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr...te': True}, {'id': 'deep-echo-shell', 'state': True}, {'id': 'root-heart', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-3-1', kind='powerup', x=680.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2168.0, y=465.0, power_up=None), Collectible(id='badge-3', kind='badge', x=2355.0, y=391.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-heart', 'initial_state': False, ...}, {'external': False, 'hidden': ...', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-heart', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -12.0, 'h': 170.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosyste
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[5]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 5

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce002e10>
objective = {'required_states': [{'id': 'reservoir-gate', 'state': True}, {'id': 'west-current-gate', 'state': True}, {'id': 'arch...hive-magnetic-cradle', 'state': True}, {'id': 'east-waterwheel-gate', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-5-1', kind='powerup', x=900.0, y=365.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1900.0, y=465.0, power_up=None), Collectible(id='badge-5', kind='badge', x=2025.0, y=360.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'reservoir-gate', 'initial_state': False, ...}, {'external': False, 'hidde..._state': 0, ...}, {'external': False, 'hidden': False, 'id': 'east-waterwheel-gate', 'initial_state': False, ...}, ...)
movable_object_ids = ('archive-iron-relic',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': -130.0, 'flow_y': 0... 'flow_x': 145.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': 130.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[6]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 6

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf2b410>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'COLOSSUS RUNE CORE EXPOSED — FIRE!', 'requires_complete': True, 't...': 'colossus-core-cradle-east', 'state': True}, {'id': 'weight-gallery', 'state': 1}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-6-1', kind='powerup', x=650.0, y=355.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-6', kind='badge', x=2350.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'weight-gallery', 'initial_state': 0, ...}, {'external': False, 'hidden': ...nitial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'colossus-attractor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('colossus-magnetic-core',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='colossus-west-attractor', type='attract', center=(1800.0, 350.0), radius=650, strength=900, falloff='li...le'}), source_id='colossus-repeller', source_value=2, when=None, enabled=True, max_acceleration=900, occlusion='none'))
current_zones = ({'flow_x': 90.0, 'flow_y': -12.0, 'h': 175.0, 'id': 'colossus-upper-current', ..
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[8]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 8

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caea9400>
objective = {'required_states': [{'id': 'basalt-baffle-a', 'state': 1}, {'id': 'basalt-baffle-b', 'state': 3}, {'id': 'crystal-regulator', 'state': True}, {'id': 'rift-vent', 'state': 2}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-cha...erial': 'hollow', 'w': 140.0, ...}, {'h': 145.0, 'id': 'regulator-stone-return', 'material': 'stone', 'w': 100.0, ...})
sonar_range = 820.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 110.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': -120.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'e
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[10]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 10

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace5cd0>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'flow_response': 0.8, ...}, {'active_value': 
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[11]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 11

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caea9fd0>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 125.0, 'flow_y': 0.0, 'h': 190.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[12]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 12

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc72f0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'KELP GUARDIAN ROOT HEART EXPOSED — FIRE!', 'requires_complete': Tr...e}, {'id': 'spore-pillar-b', 'state': True}, {'id': 'spore-pillar-c', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-12-1', kind='powerup', x=652.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2200.0, y=465.0, power_up=None), Collectible(id='badge-12', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-valve', 'initial_state': False, ...}, {'external': False, 'hidden': ...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'spore-pillar-c', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': -8.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 68.0, 'flow_y': 0.0, 'h': 125.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[14]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 14

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf282c0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devi
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[19]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 19

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce36b050>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[20]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 20

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd5a3f0>
objective = {'campaign_runtime': {'east_weight_gate': [{'id': 'root-current-valve', 'state': True}, {'id': 'hidden-root-rune-b', '...: 'yggdrasil-repel-anchor', 'state': 2}, {'id': 'hidden-root-rune-a', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-20-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-20-5', kind='checkpoint', x=2070.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-root-weight', 'initial_state': 0, ...}, {'external': False, 'hidden'...ial_state': 0, ...}, {'external': False, 'hidden': True, 'id': 'hidden-root-rune-a', 'initial_state': False, ...}, ...)
movable_object_ids = ('west-root-weight', 'east-root-weight'), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=()
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[21]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 21

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5761: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caea8500>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = N
```

### FAILED: tests.test_custom_level :: test_campaign_echo_material_returns_match_custom_runtime_for_every_surface[8]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 8

    @pytest.mark.parametrize("number", [8, 9, 19])
    def test_campaign_echo_material_returns_match_custom_runtime_for_every_surface(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5797: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce36b6b0>
objective = {'required_states': [{'id': 'basalt-baffle-a', 'state': 1}, {'id': 'basalt-baffle-b', 'state': 3}, {'id': 'crystal-regulator', 'state': True}, {'id': 'rift-vent', 'state': 2}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-cha...erial': 'hollow', 'w': 140.0, ...}, {'h': 145.0, 'id': 'regulator-stone-return', 'material': 'stone', 'w': 100.0, ...})
sonar_range = 820.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 110.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': -120.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 135.0, 'flow_y': 0.0, 'h': 180.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: 
```

### FAILED: tests.test_custom_level :: test_campaign_echo_material_returns_match_custom_runtime_for_every_surface[9]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 9

    @pytest.mark.parametrize("number", [8, 9, 19])
    def test_campaign_echo_material_returns_match_custom_runtime_for_every_surface(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5797: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce003980>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, A
```

### FAILED: tests.test_custom_level :: test_campaign_echo_material_returns_match_custom_runtime_for_every_surface[19]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 19

    @pytest.mark.parametrize("number", [8, 9, 19])
    def test_campaign_echo_material_returns_match_custom_runtime_for_every_surface(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        campaign = Game(level_number=number)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5797: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd588f0>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 26.0, 'x': 4250.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, '
```

### FAILED: tests.test_custom_level :: test_level_seven_acoustic_material_attenuation_and_absorbing_wall_occlusion_match

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_seven_acoustic_material_attenuation_and_absorbing_wall_occlusion_match() -> None:
        document = from_campaign_level(create_campaign_level(7))
        campaign = Game(level_number=7)
>       custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:5828: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf5eb70>
objective = {'acoustic_memory': {'bounds': {'h': 230.0, 'w': 660.0, 'x': 2050.0, 'y': 200.0}, 'console': {'radius': 120.0, 'x': 23...te': True}, {'id': 'vault-beacon', 'state': True}, {'id': 'resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'material': 'hollow', 'w': 120.0, ...})
sonar_range = 760.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping
```

### FAILED: tests.test_custom_level :: test_level_ten_kelp_fields_match_custom_runtime_growth_gate_and_entanglement

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_level_ten_kelp_fields_match_custom_runtime_growth_gate_and_entanglement() -> None:
        from orca_game.level_ten import LEVEL_TEN_FIELDS, LevelTenPuzzle
    
        document = from_campaign_level(create_campaign_level(10))
        assert len(document["kelp_fields"]) == len(LEVEL_TEN_FIELDS)
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
>       game = Game(custom_level=imported)

tests/test_custom_level.py:5871: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd5be60>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'flow_response': 0.8, ...}, {'active_value': True, 'device_id': 'side-root-switch', 'entangle_strength': 0.7, 'flow_response': 0.9, ...})
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float
```

### FAILED: tests.test_custom_level :: test_custom_scatter_capture_moves_school_and_round_trips_live_member_state

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_scatter_capture_moves_school_and_round_trips_live_member_state() -> None:
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        profile = _custom_predator_prey_profile()
        profile["relationships"][0]["outcome"] = "scatter"
        profile["roster"][1]["group_id"] = "silver-minnow-school"
        objective = {"type": "reach_exit"}
>       puzzle = CustomLevelPuzzle(objective, predator_prey=profile)

tests/test_custom_level.py:6458: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd5adb0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = {'bounds': [0.0, 0.0, 500.0, 300.0], 'occluders': [], 'puzzle_tags': [], 'recovery_speed': 90.0, ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(s
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_runtime_preserves_ordered_root_weight_mechanics

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_twenty_runtime_preserves_ordered_root_weight_mechanics() -> None:
        runtime = {
            "weight_speed": 220.0,
            "west_weight_start": [850.0, 345.0],
            "west_weight_target": [1200.0, 345.0],
            "east_weight_start": [3300.0, 345.0],
            "east_weight_target": [3600.0, 345.0],
            "root_objects": _test_world_tree_root_objects(),
        }
        movable_ids = ("west-root-weight", "east-root-weight")
        device_ids = (
            "root-current-valve", "yggdrasil-gravity-anchor", "yggdrasil-repel-anchor",
            "hidden-root-rune-a", "hidden-root-rune-b", "west-root-weight",
            "east-root-weight", "west-root-plate", "east-root-plate",
            "world-tree-mirror", "world-root-prism",
        )
>       puzzle = _campaign_runtime_puzzle("world_tree_roots", runtime, device_ids, movable_ids)

tests/test_custom_level.py:6542: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:6488: in _campaign_runtime_puzzle
    return CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caee4d10>
objective = {'campaign_runtime': {'east_weight_start': [3300.0, 345.0], 'east_weight_target': [3600.0, 345.0], 'kind': 'world_tree...04.0, 50.0], ...}}, ...}, 'required_states': [{'id': 'root-current-valve', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'id': 'root-current-valve', 'x': 100.0, 'y': 300.0}, {'id': 'yggdrasil-gravity-anchor', 'x': 220.0, 'y': 300.0}, {'i... 300.0}, {'id': 'hidden-root-rune-b', 'x': 580.0, 'y': 300.0}, {'id': 'west-root-weight', 'x': 700.0, 'y': 300.0}, ...]
movable_object_ids = ('west-root-weight', 'east-root-weight'), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, l
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_one_runtime_preserves_rune_gate_and_root_cradle

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_twenty_one_runtime_preserves_rune_gate_and_root_cradle() -> None:
        runtime = {
            "anchor_start": [3000.0, 345.0],
            "anchor_target_x": 3400.0,
            "anchor_speed": 220.0,
            "root_objects": _test_ragnarok_root_object(),
        }
        device_ids = (
            "fjord-rune-a", "fjord-rune-b", "fjord-rune-c", "root-valve",
            "ragnarok-gravity-anchor", "root-anchor", "root-cradle",
            "hidden-aurora-receiver", "sanctum-wheel", "sanctum-prism",
        )
>       puzzle = _campaign_runtime_puzzle(
            "ragnarok_sanctum", runtime, device_ids, ("root-anchor",),
        )

tests/test_custom_level.py:6597: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:6488: in _campaign_runtime_puzzle
    return CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caee4e30>
objective = {'campaign_runtime': {'anchor_speed': 220.0, 'anchor_start': [3000.0, 345.0], 'anchor_target_x': 3400.0, 'kind': 'ragnarok_sanctum', ...}, 'required_states': [{'id': 'fjord-rune-a', 'state': True}], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'id': 'fjord-rune-a', 'x': 100.0, 'y': 300.0}, {'id': 'fjord-rune-b', 'x': 220.0, 'y': 300.0}, {'id': 'fjord-rune-c'... 300.0}, {'id': 'ragnarok-gravity-anchor', 'x': 580.0, 'y': 300.0}, {'id': 'root-anchor', 'x': 700.0, 'y': 300.0}, ...]
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
       
```

### FAILED: tests.test_custom_level :: test_imported_level_twenty_uses_two_gated_magnetic_root_objects

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_imported_level_twenty_uses_two_gated_magnetic_root_objects() -> None:
        document = from_campaign_level(create_campaign_level(20))
        objects = {item["id"]: item for item in document["movable_objects"]}
        fields = {item["id"]: item for item in document["movable_fields"]}
        devices = {item["id"]: item for item in document["puzzle_devices"]}
    
        assert set(objects) >= {"west-root-weight", "east-root-weight"}
        assert set(fields) >= {"yggdrasil-west-root-well", "yggdrasil-east-root-well"}
        assert objects["west-root-weight"]["stops"] == [[850.0, 345.0], [1200.0, 345.0]]
        assert objects["east-root-weight"]["stops"] == [[3300.0, 345.0], [3600.0, 345.0]]
        assert objects["east-root-weight"]["requires"] == [
            {"id": "hidden-root-rune-b", "state": True},
        ]
        assert fields["yggdrasil-west-root-well"]["object_ids"] == ["west-root-weight"]
        assert fields["yggdrasil-west-root-well"]["controller_id"] == "yggdrasil-gravity-anchor"
        assert fields["yggdrasil-west-root-well"]["requires"] == [
            {"id": "root-current-valve", "state": True},
        ]
        assert fields["yggdrasil-east-root-well"]["object_ids"] == ["east-root-weight"]
        assert fields["yggdrasil-east-root-well"]["controller_id"] == "yggdrasil-repel-anchor"
        assert fields["yggdrasil-east-root-well"]["requires"] == [
            {"id": "hidden-root-rune-b", "state": True},
        ]
        for device_id in ("west-root-weight", "west-root-plate", "east-root-weight", "east-root-plate"):
            assert devices[device_id]["interaction_enabled"] is False
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
    
>       game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:6657: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.Cu
```

### FAILED: tests.test_custom_level :: test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position() -> None:
        document = from_campaign_level(create_campaign_level(21))
        objects = {item["id"]: item for item in document["movable_objects"]}
        fields = {item["id"]: item for item in document["movable_fields"]}
        assert "root-anchor" in objects
        root_field = fields["ragnarok-root-well"]
        assert root_field["controller_id"] == "ragnarok-gravity-anchor"
        assert root_field["x"] == 3400.0 and root_field["y"] == 345.0
        assert root_field["radius"] == 520.0 and root_field["strength"] == 220.0
        assert root_field["object_ids"] == ["root-anchor"]
        assert root_field["requires"] == [{"id": "root-valve", "state": True}]
        assert objects["root-anchor"]["requires"] == [{"id": "root-valve", "state": True}]
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
    
>       game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:6716: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf2ade0>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_sta
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_one_sonar_gate_and_revealed_state_survive_resume

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_twenty_one_sonar_gate_and_revealed_state_survive_resume() -> None:
        document = from_campaign_level(create_campaign_level(21))
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )

tests/test_custom_level.py:6780: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cacdac90>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cool
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_one_duet_cache_is_revealed_only_by_authored_occupancy

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_twenty_one_duet_cache_is_revealed_only_by_authored_occupancy() -> None:
        document = from_campaign_level(create_campaign_level(21))
        cache = next(
            item for item in document["puzzle_devices"]
            if item["id"] == "sanctum-duet-cache"
        )
        assert cache["hidden"] is True
        assert cache["sonar_reveal"] is False
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
        )

tests/test_custom_level.py:6814: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05c080>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player 
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_import_preserves_campaign_sonar_range

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_twenty_import_preserves_campaign_sonar_range() -> None:
        document = from_campaign_level(create_campaign_level(20))
        assert document["sonar_range"] == 900.0
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
        )

tests/test_custom_level.py:6852: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc7e30>
objective = {'campaign_runtime': {'east_weight_gate': [{'id': 'root-current-valve', 'state': True}, {'id': 'hidden-root-rune-b', '...: 'yggdrasil-repel-anchor', 'state': 2}, {'id': 'hidden-root-rune-a', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'west-root-weight', 'initial_state': 0, ...}, {'external': False, 'hidden'...ial_state': 0, ...}, {'external': False, 'hidden': True, 'id': 'hidden-root-rune-a', 'initial_state': False, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        s
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics() -> None:
        document = from_campaign_level(create_campaign_level(15))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["kind"] == "aurora_vault"
        assert runtime["beacon_sequence"] == ["low-beacon", "vault-beacon", "crown-beacon"]
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )

tests/test_custom_level.py:6866: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc5fa0>
objective = {'boss_station': {'cooldown_seconds': 1.3000000000000003, 'hint': 'ICE LEVIATHAN HEART EXPOSED — FIRE!', 'min_safe_sec...te': True}, {'id': 'prism-wheel', 'state': 2}, {'id': 'aurora-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'low-beacon', 'initial_state': False, ...}, {'external': False, 'hidden': ...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'aurora-prism', 'initial_state': False, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_
```

### FAILED: tests.test_custom_level :: test_custom_level_sixteen_sonar_keeps_sponge_receiver_behind_deflector_gate

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_sixteen_sonar_keeps_sponge_receiver_behind_deflector_gate() -> None:
        document = from_campaign_level(create_campaign_level(16))
        receiver = next(
            item for item in document["puzzle_devices"]
            if item["id"] == "hidden-sponge-receiver"
        )
        prerequisite = [{"id": "north-deflector", "state": 2}]
        assert receiver["hidden"] is True
        assert receiver["reveal_requires"] == prerequisite
        assert receiver["requires"] == prerequisite
    
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
        )

tests/test_custom_level.py:6924: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb05ffb0>
objective = {'required_states': [{'id': 'north-station-valve', 'state': True}, {'id': 'north-pressure-core', 'state': 1}, {'id': '... 'hidden-sponge-receiver', 'state': True}, {'id': 'lower-lock-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'north-station-valve', 'initial_state': False, ...}, {'external': False, '..._state': False, ...}, {'external': False, 'hidden': False, 'id': 'lower-lock-valve', 'initial_state': False, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
       
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_boss_station_resets_the_successful_divers_recovery_timer

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_fifteen_boss_station_resets_the_successful_divers_recovery_timer() -> None:
        document = from_campaign_level(create_campaign_level(15))
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )

tests/test_custom_level.py:6947: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbdc7770>
objective = {'boss_station': {'cooldown_seconds': 1.3000000000000003, 'hint': 'ICE LEVIATHAN HEART EXPOSED — FIRE!', 'min_safe_sec...te': True}, {'id': 'prism-wheel', 'state': 2}, {'id': 'aurora-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'low-beacon', 'initial_state': False, ...}, {'external': False, 'hidden': ...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'aurora-prism', 'initial_state': False, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_da
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver() -> None:
        document = from_campaign_level(create_campaign_level(15))
        profile = document["objective"]["campaign_runtime"]["frost_profile"]
        assert profile["bounds"] == [2760.0, 250.0, 520.0, 205.0]
        assert profile["max_exposure_seconds"] == 9.0
        assert profile["recovery_seconds"] == 5.0
        assert profile["damage_interval_seconds"] == 2.5
    
>       puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )

tests/test_custom_level.py:6981: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caf29460>
objective = {'boss_station': {'cooldown_seconds': 1.3000000000000003, 'hint': 'ICE LEVIATHAN HEART EXPOSED — FIRE!', 'min_safe_sec...te': True}, {'id': 'prism-wheel', 'state': 2}, {'id': 'aurora-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (), enemy_count = 0
devices = [{'external': False, 'hidden': False, 'id': 'low-beacon', 'initial_state': False, ...}, {'external': False, 'hidden': ...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'aurora-prism', 'initial_state': False, ...}, ...]
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else 
```

### FAILED: tests.test_custom_level_catalog :: test_custom_game_factory_validates_and_starts_the_selected_file

- Where: `tests.test_custom_level_catalog`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_custom_game_factory_valid0')

    def test_custom_game_factory_validates_and_starts_the_selected_file(tmp_path: Path) -> None:
        pygame.init()
        document = new_document()
        document["name"] = "Playable Reef"
        path = tmp_path / "playable.orcalevel.json"
        save_level(path, document)
    
>       game = create_custom_level_game(path)

tests/test_custom_level_catalog.py:62: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/app.py:40: in create_custom_level_game
    game = Game(
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd637a0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if sel
```

### FAILED: tests.test_custom_level_catalog :: test_custom_run_does_not_write_campaign_progress_or_resume

- Where: `tests.test_custom_level_catalog`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_custom_run_does_not_write0')

    def test_custom_run_does_not_write_campaign_progress_or_resume(tmp_path: Path) -> None:
        pygame.init()
        document = new_document()
        path = tmp_path / "isolated.orcalevel.json"
        save_level(path, document)
>       game = create_custom_level_game(path)

tests/test_custom_level_catalog.py:76: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/app.py:40: in create_custom_level_game
    game = Game(
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbd633e0>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
```

### FAILED: tests.test_editor_accessibility :: test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics

- Where: `tests.test_editor_accessibility`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
make_editor = <function make_editor.<locals>.factory at 0x7e56cbe66660>, tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_keyboard_only_walkthrough0')

    def test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics(make_editor, tmp_path) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            _key(editor, pygame.K_8)
            _choose_tool_by_keyboard(editor, "movable object")
            _key(editor, pygame.K_RETURN)
            assert len(editor.doc["movable_objects"]) == 1
    
            _choose_tool_by_keyboard(editor, "movable stop")
            for key in (pygame.K_l, pygame.K_l, pygame.K_i):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            for key in (pygame.K_l, pygame.K_l, pygame.K_k):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            assert len(editor.doc["movable_objects"][0]["stops"]) == 2
    
            _choose_tool_by_keyboard(editor, "magnetic field")
            _key(editor, pygame.K_RETURN)
            _choose_tool_by_keyboard(editor, "current zone")
            for key in (pygame.K_l, pygame.K_l, pygame.K_l):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            _choose_tool_by_keyboard(editor, "surface profile")
            for key in (pygame.K_i, pygame.K_i):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
    
            errors = [issue.message for issue in validate_level(editor.doc) if issue.severity == "error"]
            assert not errors, errors
            path = tmp_path / "keyboard-only.orcalevel.json"
            editor.path = path
            _key(editor, pygame.K_s, pygame.KMOD_CTRL)
            restored = load_level(str(path))
            assert restored == editor.doc
>           game = Game(custom_level=to_campaign_level(restored), custom_objective=restored["objective"])

tests/test_editor_accessibility.py:170: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_editor_native_profile_authoring :: test_native_profile_canvas_tools_create_select_and_move_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert 'none' is None

```
def test_native_profile_canvas_tools_create_select_and_move_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["puzzle_devices"] = [
                _device("memory-reveal"), _device("shade-plate-switch", 260, 120),
            ]
            editor.doc["echo_surfaces"] = [
                {"id": "echo-a", "x": 180, "y": 260, "w": 120, "h": 18, "material": "stone"},
                {"id": "echo-b", "x": 420, "y": 260, "w": 120, "h": 18, "material": "crystal"},
            ]
    
            editor.tool = "acoustic_chamber"
            editor.place_rectangle((400, 100), (800, 420))
            memory = editor.doc["objective"]["acoustic_memory"]
            assert memory["bounds"] == {"x": 400, "y": 100, "w": 400, "h": 320}
            assert memory["required_surface_ids"] == ["echo-a", "echo-b"]
    
            editor.tool = "acoustic_console"
            editor.place((560, 250))
            assert memory["console"]["x"] == 560
            assert memory["console"]["y"] == 250
            assert hit_test(editor.doc, (560, 250)) == ("acoustic_console", 0)
    
            editor.tool = "shade_plate"
            editor.place_rectangle((900, 300), (1040, 360))
            plate = editor.doc["objective"]["shade"]["plates"][0]
            assert plate["device_id"] == "memory-reveal"
            editor._apply_inspector_value("device_id", "shade-plate-switch")
            assert plate["device_id"] == "shade-plate-switch"
    
            editor.tool = "companion_start"
            editor.place((1280, 220))
            companion = editor.doc["objective"]["companion"]
            assert companion["start"] == {"x": 1280.0, "y": 220.0}
    
            editor.tool = "companion_task"
            editor.place((1480, 250))
            assert companion["task"]["x"] == 1480.0
            assert companion["task"]["y"] == 250.0
            assert companion["task"]["device_id"] == "memory-reveal"
            assert hit_test(editor.doc, (1280, 220)) == ("companion_start", 0)
            assert hit_test(editor.doc, (1480, 250)) == ("companion_task", 0)
    
            editor._translate_profile_canvas_object("companion_start", 0, 16, -16)
            assert companion["start"] == {"x": 1296.0, "y": 204.0}
    
            editor.selected = ("companion_task", 0)
            task_fields = {row[0]: row for row in editor._inspector_specs
```

### FAILED: tests.test_editor_native_profile_authoring :: test_companion_actor_can_be_placed_edited_and_saved_visually

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert False

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_companion_actor_can_be_pl0')

    def test_companion_actor_can_be_placed_edited_and_saved_visually(tmp_path) -> None:
        editor = Editor(create_window=False)
        try:
            assert ("Companion actor", "companion_start") in PALETTE
            editor.tool = "companion_start"
            editor.place((480, 320))
    
            companion = editor.doc["objective"]["companion"]
            assert companion["start"] == {"x": 480.0, "y": 320.0}
            assert hit_test(editor.doc, (480, 320)) == ("companion_start", 0)
    
            fields = {row[0]: row for row in editor._inspector_specs()}
>           assert {
                "objective.companion.name",
                "objective.companion.start.x",
                "objective.companion.start.y",
                "objective.companion.speed",
                "objective.companion.bounds.0",
            }.issubset(fields)
E           AssertionError: assert False
E            +  where False = <built-in method issubset of set object at 0x7e56cb204580>({'x': ('x', 'X', 480.0, 'number', ()), 'y': ('y', 'Y', 320.0, 'number', ())})
E            +    where <built-in method issubset of set object at 0x7e56cb204580> = {'objective.companion.bounds.0', 'objective.companion.name', 'objective.companion.speed', 'objective.companion.start.x', 'objective.companion.start.y'}.issubset

tests/test_editor_native_profile_authoring.py:303: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

- Where: `tests.test_editor_smoke`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
make_editor = <function make_editor.<locals>.factory at 0x7e56cb341260>, source_kind = 'examples'

    @pytest.mark.parametrize("source_kind", ["examples", "campaign"])
    def test_real_editor_and_custom_runtime_smoke(make_editor, source_kind: str) -> None:
        """Exercise the real window/draw path and custom runtime without a physical display."""
        from orca_game.custom_level import load_level
    
        root = Path(__file__).resolve().parents[1]
        if source_kind == "examples":
            documents = [
                load_level(str(path))
                for path in sorted((root / "examples").glob("*.orcalevel.json"))
            ]
        else:
            documents = [
                from_campaign_level(create_campaign_level(number))
                for number in range(1, 22)
            ]
    
        assert documents, f"no {source_kind} fixtures found"
        editor = make_editor()
        try:
            for document in documents:
                editor.doc = document
                editor.draw()
                editor.draw()
                for position in ((0, 0), (80, 432), (480, 480), (2400, 420), (4700, 480)):
                    editor.hit_test(position)
    
                errors = [
                    issue for issue in validate_level(document)
                    if issue.severity == "error"
                ]
                assert not errors, [issue.message for issue in errors]
    
                restored = loads_level(dumps_level(document))
                assert restored == document
>               game = Game(
                    custom_level=to_campaign_level(restored),
                    custom_objective=restored.get("objective", {"type": "reach_exit"}),
                )

tests/test_editor_smoke.py:53: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cc09d4f0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='berry-demo', kind='powerup', x
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
make_editor = <function make_editor.<locals>.factory at 0x7e56cbe668e0>, source_kind = 'campaign'

    @pytest.mark.parametrize("source_kind", ["examples", "campaign"])
    def test_real_editor_and_custom_runtime_smoke(make_editor, source_kind: str) -> None:
        """Exercise the real window/draw path and custom runtime without a physical display."""
        from orca_game.custom_level import load_level
    
        root = Path(__file__).resolve().parents[1]
        if source_kind == "examples":
            documents = [
                load_level(str(path))
                for path in sorted((root / "examples").glob("*.orcalevel.json"))
            ]
        else:
            documents = [
                from_campaign_level(create_campaign_level(number))
                for number in range(1, 22)
            ]
    
        assert documents, f"no {source_kind} fixtures found"
        editor = make_editor()
        try:
            for document in documents:
                editor.doc = document
                editor.draw()
                editor.draw()
                for position in ((0, 0), (80, 432), (480, 480), (2400, 420), (4700, 480)):
                    editor.hit_test(position)
    
                errors = [
                    issue for issue in validate_level(document)
                    if issue.severity == "error"
                ]
                assert not errors, [issue.message for issue in errors]
    
                restored = loads_level(dumps_level(document))
                assert restored == document
>               game = Game(
                    custom_level=to_campaign_level(restored),
                    custom_objective=restored.get("objective", {"type": "reach_exit"}),
                )

tests/test_editor_smoke.py:53: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cc09ef00>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!'
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: breath_zone did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x7e56cb341440>, tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_every_palette_tool_can_be0')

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
            before = dumps_level(editor.doc)
            editor.tool = tool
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
>               assert after != before, f"{tool} did not add or update an authored item"
E               AssertionError: breath_zone did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n' != '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n'

t
```

### FAILED: tests.test_editor_smoke :: test_mechanics_authoring_tools_from_empty_document

- Where: `tests.test_editor_smoke`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
make_editor = <function make_editor.<locals>.factory at 0x7e56cb342520>, tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_mechanics_authoring_tools0')

    def test_mechanics_authoring_tools_from_empty_document(make_editor, tmp_path) -> None:
        """Create each WP-2 mechanic using palette actions and round-trip the result."""
        from orca_game.editor.app import new_document
        from orca_game.custom_level import load_level
    
        editor = make_editor()
        editor.doc = new_document()
        try:
            editor.tool = "movable_object"
            editor.place((420, 350))
            object_selection = editor.selected
            assert object_selection and object_selection[0] == "movable_objects"
            movable = editor.doc["movable_objects"][object_selection[1]]
            assert movable["bounds"][0] <= movable["x"] <= movable["bounds"][1]
    
            editor.tool = "movable_stop"
            editor.place((500, 350))
            editor.place((560, 390))
            assert len(movable["stops"]) == 2
    
            # Magnetic fields require an existing puzzle-device controller
            # as well as a movable object; author the controller from the palette.
            editor.tool = "puzzle_device"
            editor.place((460, 350))
    
            editor.tool = "magnetic_field"
            editor.place((480, 350))
            assert editor.doc["movable_fields"][0]["object_ids"] == [movable["id"]]
            assert editor.doc["movable_fields"][0]["controller_id"] == editor.doc["puzzle_devices"][0]["id"]
    
            editor.tool = "current_zone"
            editor.place((700, 360))
            zone = editor.doc["current_zones"][0]
            assert zone["w"] > 0 and zone["h"] > 0
            assert "flow_x" in zone and "flow_y" in zone
    
            editor.tool = "ecosystem_field"
            editor.place((900, 350))
            field = editor.doc["ecosystem_fields"][0]
            assert field["center"] == [900, 350]
            assert field["targets"] == ["attractible"]
    
            editor.tool = "surface_profile"
            editor.place((0, 280))
            editor.tool = "surface_opening"
            editor.place((1100, 280))
            assert editor.doc["surface_profile"]["waterline_y"] == 280
            assert len(editor.doc["surface_profile"]["holes"]) == 1
    
            output = tmp
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[1]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 1

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb9a07d0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr... 'state': True}, {'id': 'reef-anemone', 'state': True}, {'id': 'gate-bud', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2200.0, y=415.0, power_up=None), Collectible(id='badge-1', kind='badge', x=2740.0, y=378.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'outer-bud', 'initial_state': False, ...}, {'external': False, 'hidden': F...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'reef-anemone', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 82.0, 'flow_y': -18.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 62.0, 'flow_y': 24...'flow_x': 88.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 66.0, 'flow_y': 24.0, 'h': 190.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, ligh
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[2]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 2

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb43ef0>
objective = {'required_states': [{'id': 'blue-anemone', 'state': True}, {'id': 'crosscurrent-anemone', 'state': True}, {'id': 'hol...ags': ['attractible', 'repellible', 'lureable', 'flee_light'], 'follow_seconds': 8.0, ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-2-1', kind='powerup', x=960.0, y=270.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1828.0, y=465.0, power_up=None), Collectible(id='badge-2', kind='badge', x=2020.0, y=384.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'blue-anemone', 'initial_state': False, ...}, {'external': False, 'hidden'...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'garden-lantern', 'initial_state': False, ...}, ...)
movable_object_ids = ('garden-shell-weight',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='garden-cache-school-attractor', type='attract', center=(3650.0, 420.0), radius=520, strength=24, fallof...ce_id='garden-flee-lamp', source_value=True, when=None, enabled=True, max_acceleration=52, occlusion='solid_geometry'))
current_zones = ({'exclusions': [], 'flow_x': 170.0, 'flow_y': -90.0, 'h': 140.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: in
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[3]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 3

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb414c0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!', 'requires_complete': True, 'tr...te': True}, {'id': 'deep-echo-shell', 'state': True}, {'id': 'root-heart', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-3-1', kind='powerup', x=680.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2168.0, y=465.0, power_up=None), Collectible(id='badge-3', kind='badge', x=2355.0, y=391.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-heart', 'initial_state': False, ...}, {'external': False, 'hidden': ...', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-heart', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -12.0, 'h': 170.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        sel
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[4]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 4

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb40ad0>
objective = {'required_states': [{'id': 'forecourt-magnet', 'state': 1}, {'id': 'forecourt-iron-relic', 'state': 1}, {'id': 'forec...state': 1}, {'id': 'gallery-mirror', 'state': 3}, {'id': 'court-mirror', 'state': 2}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-4-1', kind='powerup', x=540.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2060.0, y=409.0, power_up=None), Collectible(id='badge-4', kind='badge', x=2100.0, y=386.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'forecourt-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden'..._state': False, ...}, {'external': False, 'hidden': False, 'id': 'forecourt-iron-relic', 'initial_state': 0, ...}, ...)
movable_object_ids = ('forecourt-iron-relic', 'sentinel-shield'), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 2, 'maxSegments': 64, 'mirrors': [{'deviceId': 'forecourt-mirror', 'normals': [[1.0, 0.0], [-0.089, 0.9...65476]], 'radius': 26.0, 'x': 3650.0, ...}], 'obstacles': [{'blocksLight': True, 'object_id': 'sentinel-shield'}], ...}
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfac
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[5]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 5

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb43800>
objective = {'required_states': [{'id': 'reservoir-gate', 'state': True}, {'id': 'west-current-gate', 'state': True}, {'id': 'arch...hive-magnetic-cradle', 'state': True}, {'id': 'east-waterwheel-gate', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-5-1', kind='powerup', x=900.0, y=365.0, power_up='sea-berry'), Collectible(id='golden-krill...nt', x=1900.0, y=465.0, power_up=None), Collectible(id='badge-5', kind='badge', x=2025.0, y=360.0, power_up=None), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'reservoir-gate', 'initial_state': False, ...}, {'external': False, 'hidde..._state': 0, ...}, {'external': False, 'hidden': False, 'id': 'east-waterwheel-gate', 'initial_state': False, ...}, ...)
movable_object_ids = ('archive-iron-relic',), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': -130.0, 'flow_y': 0... 'flow_x': 145.0, 'flow_y': 0.0, 'h': 170.0, ...}, {'exclusions': [], 'flow_x': 130.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[6]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 6

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb9a1d90>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'COLOSSUS RUNE CORE EXPOSED — FIRE!', 'requires_complete': True, 't...': 'colossus-core-cradle-east', 'state': True}, {'id': 'weight-gallery', 'state': 1}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-6-1', kind='powerup', x=650.0, y=355.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-6', kind='badge', x=2350.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'weight-gallery', 'initial_state': 0, ...}, {'external': False, 'hidden': ...nitial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'colossus-attractor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('colossus-magnetic-core',), echo_surfaces = (), sonar_range = 800.0, light_network = None
ecosystem_fields = (FieldSpec(id='colossus-west-attractor', type='attract', center=(1800.0, 350.0), radius=650, strength=900, falloff='li...le'}), source_id='colossus-repeller', source_value=2, when=None, enabled=True, max_acceleration=900, occlusion='none'))
current_zones = ({'flow_x': 90.0, 'flow_y': -12.0, 'h': 175.0, 'id': 'colossus-upper-current', ...}, {'flow_x': 105.0, 'flow_y': 12.0, 'h': 175.0, 'id': 'colossus-lower-current', ...})
kelp_fields = (), predator_
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[7]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 7

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb43590>
objective = {'acoustic_memory': {'bounds': {'h': 230.0, 'w': 660.0, 'x': 2050.0, 'y': 200.0}, 'console': {'radius': 120.0, 'x': 23...te': True}, {'id': 'vault-beacon', 'state': True}, {'id': 'resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-7-1', kind='powerup', x=900.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=1960.0, y=465.0, power_up=None), Collectible(id='badge-7', kind='badge', x=1980.0, y=392.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'mouth-beacon', 'initial_state': False, ...}, {'external': False, 'hidden':... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'cavern-stone-return', 'material': 'stone', 'w': 90.0, ...}, {'h': 160.0, 'id': 'resonance-hollow-...'material': 'stone', 'w': 100.0, ...}, {'h': 150.0, 'id': 'memory-east-hollow', 'material': 'hollow', 'w': 120.0, ...})
sonar_range = 760.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, ligh
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[8]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 8

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb41040>
objective = {'required_states': [{'id': 'basalt-baffle-a', 'state': 1}, {'id': 'basalt-baffle-b', 'state': 3}, {'id': 'crystal-regulator', 'state': True}, {'id': 'rift-vent', 'state': 2}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-8-1', kind='powerup', x=730.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-krill...465.0, power_up=None), Collectible(id='double-shot-8', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'basalt-baffle-a', 'initial_state': 0, ...}, {'external': False, 'hidden':...lator', 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-vent', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 160.0, 'id': 'vent-maze-basalt', 'material': 'absorbing', 'w': 110.0, ...}, {'h': 155.0, 'id': 'vent-hollow-cha...erial': 'hollow', 'w': 140.0, ...}, {'h': 145.0, 'id': 'regulator-stone-return', 'material': 'stone', 'w': 100.0, ...})
sonar_range = 820.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 110.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': -120.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 135.0, 'flow_y': 0.0, 'h': 180.0, ...})
kelp_fields = (), predator_prey = None

    def _
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[9]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 9

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb9a35c0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!', 'requires_complete': Tru...True}, {'id': 'light-anchor', 'state': True}, {'id': 'rift-resonant-crystal', 'state': 1}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-9-1', kind='powerup', x=620.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-krill...ckpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-9', kind='badge', x=2375.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'echo-anchor', 'initial_state': False, ...}, {'external': False, 'hidden':...tial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'rift-resonant-crystal', 'initial_state': 0, ...})
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'rift-solid-return', 'material': 'stone', 'w': 100.0, ...}, {'h': 155.0, 'id': 'rift-hollow-return', 'material': 'hollow', 'w': 130.0, ...}, {'h': 165.0, 'id': 'rift-sound-wall', 'material': 'absorbing', 'w': 80.0, ...})
sonar_range = 860.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, ligh
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[10]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 10

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb9a3590>
objective = {'companion': {'bounds': [280.0, 4550.0, 190.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 9...: 1}, {'id': 'side-root-switch', 'state': True}, {'id': 'heart-root-gate', 'state': True}], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-10-1', kind='powerup', x=912.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2140.0, y=465.0, power_up=None), Collectible(id='badge-10', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'seedling-bud', 'initial_state': False, ...}, {'external': False, 'hidden'...nitial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'heart-root-gate', 'initial_state': False, ...})
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': -18.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 12.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 92.0, 'flow_y': -6.0, 'h': 190.0, ...})
kelp_fields = ({'active_value': 0, 'device_id': 'kelp-fan', 'entangle_strength': 0.45, 'flow_response': 0.8, ...}, {'active_value': True, 'device_id': 'side-root-switch', 'entangle_strength': 0.7, 'flow_response': 0.9, ...})
predator_prey = None


```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[11]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 11

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace63f0>
objective = {'companion': {'bounds': [240.0, 4580.0, 180.0, 470.0], 'command_radius': 118.0, 'enabled': True, 'follow_distance': 1... 90.0]], 'flow_x': 125.0, ...}, 'field_tags': [], 'id': 'spore-garden-living-school', ...}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-11-1', kind='powerup', x=782.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...65.0, power_up=None), Collectible(id='double-shot-11', kind='powerup', x=2400.0, y=444.0, power_up='double-shot'), ...)
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'amber-spore-bell', 'initial_state': False, ...}, {'external': False, 'hid...ial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'mooncap-frond', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 125.0, 'flow_y': 0.0, 'h': 190.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[12]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 12

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cace5cd0>
objective = {'boss_station': {'cooldown_seconds': 0.0, 'hint': 'KELP GUARDIAN ROOT HEART EXPOSED — FIRE!', 'requires_complete': Tr...e}, {'id': 'spore-pillar-b', 'state': True}, {'id': 'spore-pillar-c', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-12-1', kind='powerup', x=652.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2200.0, y=465.0, power_up=None), Collectible(id='badge-12', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'tide-valve', 'initial_state': False, ...}, {'external': False, 'hidden': ...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'spore-pillar-c', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 115.0, 'flow_y': -8.0, 'h': 190.0, ...}, {'exclusions': [], 'flow_x': 68.0, 'flow_y': 0.0, 'h': 125.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), pr
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[13]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 13

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb9a34a0>
objective = {'required_states': [{'id': 'shore-mirror', 'state': 1}, {'id': 'blue-mirror', 'state': 3}, {'id': 'hidden-frost-recei...: 2}, {'id': 'shore-prism', 'state': True}, {'id': 'shore-ice-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-13-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2030.0, y=465.0, power_up=None), Collectible(id='badge-13', kind='badge', x=2305.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-mirror', 'initial_state': 0, ...}, {'external': False, 'hidden': Fa...l_state': False, ...}, {'external': False, 'hidden': False, 'id': 'shore-ice-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0
light_network = {'maxBounces': 4, 'maxSegments': 24, 'mirrors': [{'deviceId': 'shore-mirror', 'normals': [[1.0, 0.0], [-0.107, 0.994]]...irror', 'normals': [[1.0, 0.0], [1.0, 0.0], [-0.056, 0.998]], 'radius': 28.0, 'x': 3980.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[14]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 14

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb417f0>
objective = {'required_states': [{'id': 'west-floe', 'state': 1}, {'id': 'west-mooring', 'state': True}, {'id': 'west-current-valv...id': 'middle-mooring', 'state': True}, {'id': 'middle-current-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-14-1', kind='powerup', x=720.0, y=350.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2050.0, y=465.0, power_up=None), Collectible(id='badge-14', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-floe', 'initial_state': 0, ...}, {'external': False, 'hidden': False...te': False, ...}, {'external': False, 'hidden': False, 'id': 'middle-current-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 90.0, 'flow_y': 0.0, 'h': 175.0, ...}, {'exclusions': [], 'flow_x': 100.0, 'flow_y': 0.0, 'h': 175.0, ...})
kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | Non
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[15]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 15

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb431a0>
objective = {'boss_station': {'cooldown_seconds': 1.3000000000000003, 'hint': 'ICE LEVIATHAN HEART EXPOSED — FIRE!', 'min_safe_sec...te': True}, {'id': 'prism-wheel', 'state': 2}, {'id': 'aurora-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-15-1', kind='powerup', x=700.0, y=345.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2150.0, y=465.0, power_up=None), Collectible(id='badge-15', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'low-beacon', 'initial_state': False, ...}, {'external': False, 'hidden': ...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'aurora-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[16]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 16

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2a16d0>
objective = {'required_states': [{'id': 'north-station-valve', 'state': True}, {'id': 'north-pressure-core', 'state': 1}, {'id': '... 'hidden-sponge-receiver', 'state': True}, {'id': 'lower-lock-valve', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-16-1', kind='powerup', x=760.0, y=260.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2040.0, y=465.0, power_up=None), Collectible(id='badge-16', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'north-station-valve', 'initial_state': False, ...}, {'external': False, '..._state': False, ...}, {'external': False, 'hidden': False, 'id': 'lower-lock-valve', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[17]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 17

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2a1c10>
objective = {'required_states': [{'id': 'hidden-smoker-receiver', 'state': True}, {'id': 'west-basalt-baffle', 'state': 2}, {'id':...1}, {'id': 'smoker-cradle', 'state': True}, {'id': 'east-basalt-baffle', 'state': 3}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-17-1', kind='powerup', x=680.0, y=330.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2100.0, y=465.0, power_up=None), Collectible(id='badge-17', kind='badge', x=2355.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': True, 'id': 'hidden-smoker-receiver', 'initial_state': False, ...}, {'external': False,...al_state': False, ...}, {'external': False, 'hidden': False, 'id': 'east-basalt-baffle', 'initial_state': 0, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[18]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 18

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2a30b0>
objective = {'boss_station': {'active_state': True, 'cooldown_seconds': 1.3, 'device_id': 'hadal-sovereign-station', 'hint': 'PRES...ate': True}, {'id': 'light-coil', 'state': 3}, {'id': 'intake-prism', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-18-1', kind='powerup', x=700.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2180.0, y=465.0, power_up=None), Collectible(id='badge-18', kind='badge', x=2455.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'intake-valve', 'initial_state': False, ...}, {'external': False, 'hidden'...'initial_state': 0, ...}, {'external': False, 'hidden': False, 'id': 'intake-prism', 'initial_state': False, ...}, ...)
movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[19]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 19

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb41580>
objective = {'required_states': [{'id': 'shore-rune', 'state': True}, {'id': 'tide-rune', 'state': True}, {'id': 'sky-rune', 'stat...tate': True, 'device_id': 'shade-memory-plate', 'h': 48.0, 'inactive_state': False, ...}]}, 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-19-1', kind='powerup', x=872.0, y=442.0, power_up='sea-berry'), Collectible(id='golden-kril...kpoint', x=2020.0, y=465.0, power_up=None), Collectible(id='badge-19', kind='badge', x=2335.0, y=442.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'shore-rune', 'initial_state': False, ...}, {'external': False, 'hidden': ...initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'tide-rune', 'initial_state': False, ...}, ...)
movable_object_ids = ()
echo_surfaces = ({'h': 150.0, 'id': 'fjord-stone-return', 'material': 'stone', 'w': 86.0, ...}, {'h': 160.0, 'id': 'fjord-crystal-retu...ial': 'soft', 'w': 110.0, ...}, {'h': 165.0, 'id': 'fjord-basalt-sound-wall', 'material': 'absorbing', 'w': 72.0, ...})
sonar_range = 900.0
light_network = {'maxBounces': 2, 'maxSegments': 8, 'mirrors': [{'deviceId': 'fjord-gate', 'normals': [[1.0, 0.0], [-0.103, 0.995], [1.0, 0.0], [1.0, 0.0]], 'radius': 26.0, 'x': 4250.0, ...}], 'obstacles': [], ...}
ecosystem_fields = (), current_zones = ({'exclusions': [], 'flow_x'
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[20]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 20

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2a3890>
objective = {'campaign_runtime': {'east_weight_gate': [{'id': 'root-current-valve', 'state': True}, {'id': 'hidden-root-rune-b', '...: 'yggdrasil-repel-anchor', 'state': 2}, {'id': 'hidden-root-rune-a', 'state': True}, ...], 'type': 'complete_devices'}
collectibles = (Collectible(id='sea-berry-20-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-20-5', kind='checkpoint', x=2070.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'west-root-weight', 'initial_state': 0, ...}, {'external': False, 'hidden'...ial_state': 0, ...}, {'external': False, 'hidden': True, 'id': 'hidden-root-rune-a', 'initial_state': False, ...}, ...)
movable_object_ids = ('west-root-weight', 'east-root-weight'), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...}, {'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...}), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=()
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[21]

- Where: `tests.test_import_all_levels_playable`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
        assert not errors, (number, errors)
>       game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])

tests/test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cc156330>
objective = {'boss_station': {'cooldown_seconds': 1.2999999999999998, 'hint': 'FROST JÖTUNN HEART EXPOSED — FIRE!', 'radius': 132....nctum-duet-cache', 'dawn_device': 'sanctum-dawn-role', 'dusk_device': 'sanctum-dusk-role', 'min_players': 2, ...}, ...}
collectibles = (Collectible(id='sea-berry-21-1', kind='powerup', x=700.0, y=340.0, power_up='sea-berry'), Collectible(id='golden-kril...010.0, y=410.0, power_up=None), Collectible(id='checkpoint-21-5', kind='checkpoint', x=2180.0, y=420.0, power_up=None))
enemy_count = 4
devices = ({'external': False, 'hidden': False, 'id': 'fjord-rune-a', 'initial_state': False, ...}, {'external': False, 'hidden'... 'initial_state': False, ...}, {'external': False, 'hidden': False, 'id': 'root-anchor', 'initial_state': 0, ...}, ...)
movable_object_ids = ('root-anchor',), echo_surfaces = (), sonar_range = 900.0, light_network = None, ecosystem_fields = ()
current_zones = ({'exclusions': [], 'flow_x': 105.0, 'flow_y': 0.0, 'h': 180.0, ...},), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None
```

### FAILED: tests.test_predator_prey :: test_custom_puzzle_exposes_predator_prey_checkpoint_hooks

- Where: `tests.test_predator_prey`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_exposes_predator_prey_checkpoint_hooks():
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
>       puzzle = CustomLevelPuzzle(
            {"type": "reach_exit"},
            predator_prey=_runtime_profile(),
        )

tests/test_predator_prey.py:1080: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caea8d70>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = {'bounds': [0, 0, 500, 500], 'recovery_targets': {'minnow-1': {'x': 220, 'y': 100}}, 'relationships': [{'id': 'reef-hu... 'reef-hunter', 'x': 100, ...}, {'active': True, 'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, ...}], ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]
```

### FAILED: tests.test_predator_prey :: test_custom_puzzle_ecosystem_checkpoint_round_trips_school_companion_and_hunts

- Where: `tests.test_predator_prey`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_ecosystem_checkpoint_round_trips_school_companion_and_hunts():
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        profile = _runtime_profile()
        objective = {
            "type": "reach_exit",
            "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
            "companion": {
                "enabled": True, "start": {"x": 140, "y": 120},
                "bounds": [0, 500, 0, 500],
            },
        }
>       source = CustomLevelPuzzle(objective, predator_prey=profile)

tests/test_predator_prey.py:1103: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caea88c0>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (), enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = ()
kelp_fields = ()
predator_prey = {'bounds': [0, 0, 500, 500], 'recovery_targets': {'minnow-1': {'x': 220, 'y': 100}}, 'relationships': [{'id': 'reef-hu... 'reef-hunter', 'x': 100, ...}, {'active': True, 'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, ...}], ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposu
```

### FAILED: tests.test_predator_prey :: test_custom_puzzle_ecosystem_restore_rejects_bad_state_atomically

- Where: `tests.test_predator_prey`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_puzzle_ecosystem_restore_rejects_bad_state_atomically():
        from copy import deepcopy
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        profile = _runtime_profile()
        objective = {
            "type": "reach_exit",
            "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
            "companion": {
                "enabled": True, "start": {"x": 140, "y": 120},
                "bounds": [0, 500, 0, 500],
            },
        }
>       puzzle = CustomLevelPuzzle(objective, predator_prey=profile)

tests/test_predator_prey.py:1134: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caff51f0>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (), enemy_count = 0, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = ()
kelp_fields = ()
predator_prey = {'bounds': [0, 0, 500, 500], 'recovery_targets': {'minnow-1': {'x': 220, 'y': 100}}, 'relationships': [{'id': 'reef-hu... 'reef-hunter', 'x': 100, ...}, {'active': True, 'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, ...}], ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_control_active = False
    
```

### FAILED: tests.test_predator_prey :: test_game_exposes_custom_ecosystem_checkpoint_api

- Where: `tests.test_predator_prey`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_game_exposes_custom_ecosystem_checkpoint_api():
        from dataclasses import replace
        from orca_game.game import Game
        from orca_game.world import create_campaign_level
    
        profile = _runtime_profile()
        level = replace(create_campaign_level(1), predator_prey=profile)
        objective = {
            "type": "reach_exit",
            "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
            "companion": {
                "enabled": True, "start": {"x": 140, "y": 120},
                "bounds": [0, 500, 0, 500],
            },
        }
>       game = Game(custom_level=level, custom_objective=objective)

tests/test_predator_prey.py:1160: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56caff7200>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520, y=350, power_up='sea-berry'), Collectible(id='golden-krill-1-2...ind='checkpoint', x=2200, y=415, power_up=None), Collectible(id='badge-1', kind='badge', x=2740, y=378, power_up=None))
enemy_count = 4, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = {'bounds': [0, 0, 500, 500], 'recovery_targets': {'minnow-1': {'x': 220, 'y': 100}}, 'relationships': [{'id': 'reef-hu... 'reef-hunter', 'x': 100, ...}, {'active': True, 'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, ...}], ...}

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[s
```

### FAILED: tests.test_resume_data :: test_custom_ecosystem_resume_round_trips_and_isolated_store

- Where: `tests.test_resume_data`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_custom_ecosystem_resume_r0')

    def test_custom_ecosystem_resume_round_trips_and_isolated_store(tmp_path):
        from orca_game.resume_data import (
            CustomResumeDataStore, restore_custom_game, snapshot_custom_game,
        )
    
        level_id = "a" * 64
>       source = _custom_resume_game()

tests/test_resume_data.py:444: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_resume_data.py:431: in _custom_resume_game
    return Game(
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb266d20>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520, y=350, power_up='sea-berry'), Collectible(id='golden-krill-1-2...ind='checkpoint', x=2200, y=415, power_up=None), Collectible(id='badge-1', kind='badge', x=2740, y=378, power_up=None))
enemy_count = 4, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_pla
```

### FAILED: tests.test_resume_data :: test_custom_resume_rejects_changed_level_and_invalid_ecosystem_atomically

- Where: `tests.test_resume_data`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_resume_rejects_changed_level_and_invalid_ecosystem_atomically():
        import copy
        import pytest
        from orca_game.resume_data import restore_custom_game, snapshot_custom_game
    
        level_id = "b" * 64
>       source = _custom_resume_game()

tests/test_resume_data.py:478: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_resume_data.py:431: in _custom_resume_game
    return Game(
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb264530>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520, y=350, power_up='sea-berry'), Collectible(id='golden-krill-1-2...ind='checkpoint', x=2200, y=415, power_up=None), Collectible(id='badge-1', kind='badge', x=2740, y=378, power_up=None))
enemy_count = 4, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.fros
```

### FAILED: tests.test_resume_data :: test_custom_resume_store_clears_only_its_document_checkpoint

- Where: `tests.test_resume_data`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_custom_resume_store_clear0')

    def test_custom_resume_store_clears_only_its_document_checkpoint(tmp_path):
        from orca_game.resume_data import CustomResumeDataStore, snapshot_custom_game
    
        level_id = "d" * 64
        path = tmp_path / "level.resume.json"
        store = CustomResumeDataStore(path, level_id)
>       assert store.save_if_changed(snapshot_custom_game(_custom_resume_game(), level_id))

tests/test_resume_data.py:500: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_resume_data.py:431: in _custom_resume_game
    return Game(
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cb2661b0>
objective = {'companion': {'bounds': [0, 500, 0, 500], 'enabled': True, 'start': {'x': 140, 'y': 120}}, 'school': {'bounds': [0, 0, 500, 500], 'start': [100, 120]}, 'type': 'reach_exit'}
collectibles = (Collectible(id='sea-berry-1-1', kind='powerup', x=520, y=350, power_up='sea-berry'), Collectible(id='golden-krill-1-2...ind='checkpoint', x=2200, y=415, power_up=None), Collectible(id='badge-1', kind='badge', x=2740, y=378, power_up=None))
enemy_count = 4, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_pro
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...d.py': 1, ...} == {'custom_leve...d.py': 1, ...}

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
        assert actual == expected
    
        package_root = Path(__file__).resolve().parents[1] / "orca_game"
        audited_sites = {}
        for path in package_root.rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            matches = re.findall(
                r"\b(?:level_number|(?:self\.)?world\.number|(?:self\.)?level\.number)\s*==\s*\d+",
                source,
            )
            if matches:
                audited_sites[path.relative_to(package_root).as_posix()] = len(matches)
        # Reviewed 2026-12-15. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_run_save_guards_block_progress_and_resume_writes

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_run_save_guards_block_progress_and_resume_writes() -> None:
        from orca_game.app import _save_campaign_progress, _save_campaign_resume
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
        class RecordingStore:
            def __init__(self):
                self.writes = []
    
            def save_if_changed(self, value):
                self.writes.append(value)
                return True
    
        class ForbiddenProgress:
            def export_progress(self):
                raise AssertionError("custom runs must not export campaign progress")
    
        from orca_game.custom_level import loads_level
        document = {
            "format": "orca-level", "version": 1, "name": "Isolation",
            "realm": "coral-coast", "width": 4800, "height": 840,
            "start": {"x": 80, "y": 432},
            "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
            "background": {"top": "#0b7189", "bottom": "#43c6ac"},
            "theme": {"terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
                      "detail": "#ffe0a8", "style": "coral"},
            "objective": {"type": "reach_exit"}, "boss": None,
            "platforms": [{"id": "floor", "x": 0, "y": 480, "w": 4800, "h": 80}],
            "hazards": [], "decorations": [], "enemies": [], "collectibles": [],
        }
>       game = Game(custom_level=to_campaign_level(loads_level(json.dumps(document))))

tests/test_wp7_engine_hardening.py:175: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4e780>, objective = {'type': 'reach_exit'}, collectibles = (), enemy_count = 0, devices = (), movable_object_ids = ()
echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: in
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_trigger_and_completion_for_every_objective[objective0]

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
objective = {'type': 'reach_exit'}

    @pytest.mark.parametrize("objective", [
        {"type": "reach_exit"},
        {"type": "collect_all_badges"},
        {"type": "collect_n", "count": 1, "target": "powerup"},
        {"type": "defeat_boss"},
        {"type": "defeat_all_enemies"},
    ])
    def test_custom_boss_trigger_and_completion_for_every_objective(objective):
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
>       game = Game(
            custom_level=to_campaign_level(_custom_boss_document(objective)),
            custom_objective=objective,
        )

tests/test_wp7_engine_hardening.py:222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4d790>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_trigger_and_completion_for_every_objective[objective1]

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
objective = {'type': 'collect_all_badges'}

    @pytest.mark.parametrize("objective", [
        {"type": "reach_exit"},
        {"type": "collect_all_badges"},
        {"type": "collect_n", "count": 1, "target": "powerup"},
        {"type": "defeat_boss"},
        {"type": "defeat_all_enemies"},
    ])
    def test_custom_boss_trigger_and_completion_for_every_objective(objective):
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
>       game = Game(
            custom_level=to_campaign_level(_custom_boss_document(objective)),
            custom_objective=objective,
        )

tests/test_wp7_engine_hardening.py:222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4ce00>, objective = {'type': 'collect_all_badges'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
  
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_trigger_and_completion_for_every_objective[objective2]

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
objective = {'count': 1, 'target': 'powerup', 'type': 'collect_n'}

    @pytest.mark.parametrize("objective", [
        {"type": "reach_exit"},
        {"type": "collect_all_badges"},
        {"type": "collect_n", "count": 1, "target": "powerup"},
        {"type": "defeat_boss"},
        {"type": "defeat_all_enemies"},
    ])
    def test_custom_boss_trigger_and_completion_for_every_objective(objective):
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
>       game = Game(
            custom_level=to_campaign_level(_custom_boss_document(objective)),
            custom_objective=objective,
        )

tests/test_wp7_engine_hardening.py:222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4d310>, objective = {'count': 1, 'target': 'powerup', 'type': 'collect_n'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
     
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_trigger_and_completion_for_every_objective[objective3]

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
objective = {'type': 'defeat_boss'}

    @pytest.mark.parametrize("objective", [
        {"type": "reach_exit"},
        {"type": "collect_all_badges"},
        {"type": "collect_n", "count": 1, "target": "powerup"},
        {"type": "defeat_boss"},
        {"type": "defeat_all_enemies"},
    ])
    def test_custom_boss_trigger_and_completion_for_every_objective(objective):
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
>       game = Game(
            custom_level=to_campaign_level(_custom_boss_document(objective)),
            custom_objective=objective,
        )

tests/test_wp7_engine_hardening.py:222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4d100>, objective = {'type': 'defeat_boss'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.fro
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_trigger_and_completion_for_every_objective[objective4]

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
objective = {'type': 'defeat_all_enemies'}

    @pytest.mark.parametrize("objective", [
        {"type": "reach_exit"},
        {"type": "collect_all_badges"},
        {"type": "collect_n", "count": 1, "target": "powerup"},
        {"type": "defeat_boss"},
        {"type": "defeat_all_enemies"},
    ])
    def test_custom_boss_trigger_and_completion_for_every_objective(objective):
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
>       game = Game(
            custom_level=to_campaign_level(_custom_boss_document(objective)),
            custom_objective=objective,
        )

tests/test_wp7_engine_hardening.py:222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cdb4c890>, objective = {'type': 'defeat_all_enemies'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
  
```

### FAILED: tests.test_wp7_engine_hardening :: test_editor_playtest_runs_custom_game_without_campaign_persistence

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7e56cdb4cef0>

    def test_editor_playtest_runs_custom_game_without_campaign_persistence(monkeypatch):
        import pygame
        from orca_game.editor.app import Editor
        import orca_game.game as game_module
    
        example = Path(__file__).resolve().parents[1] / "examples" / "tutorial_reef.orcalevel.json"
        real_game = game_module.Game
        constructed = []
    
        def recording_game(*args, **kwargs):
            constructed.append(kwargs)
            return real_game(*args, **kwargs)
    
        monkeypatch.setattr(game_module, "Game", recording_game)
        quit_event = pygame.event.Event(pygame.QUIT)
        monkeypatch.setattr(pygame.event, "get", lambda: [quit_event])
        editor = Editor(str(example))
        try:
>           editor.playtest()

tests/test_wp7_engine_hardening.py:284: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/editor/editing.py:259: in playtest
    game = Game(
tests/test_wp7_engine_hardening.py:277: in recording_game
    return real_game(*args, **kwargs)
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56cbe5c170>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='berry-1', kind='powerup', x=1060.0, y=350.0, power_up='sea-berry'), Collectible(id='checkpoint-1', kind='checkpoint', x=1650.0, y=465.0, power_up=None))
enemy_count = 1, devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = ()
predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_app_loop_never_writes_campaign_progress_badges_journal_or_resume

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7e56cdb4eea0>

    def test_custom_app_loop_never_writes_campaign_progress_badges_journal_or_resume(
        monkeypatch,
    ):
        """Exercise the real App loop with recording persistence stores in custom mode."""
        import asyncio
        import pygame
        import orca_game.app as app_module
    
        example = Path(__file__).resolve().parents[1] / "examples" / "tutorial_reef.orcalevel.json"
    
        class RecordingStore:
            instances = []
    
            def __init__(self):
                self.writes = []
                self.reads = 0
                self.last_error = None
                self.__class__.instances.append(self)
    
            def load(self):
                self.reads += 1
                return {}
    
            def save_if_changed(self, value):
                self.writes.append(("save_if_changed", value))
                return True
    
            def clear(self):
                self.writes.append(("clear", None))
    
        class FakePresentation:
            def __init__(self):
                self.mode = "title"
                self.options = {
                    "music_enabled": False, "sound_enabled": False,
                    "screen_reader": False,
                }
                from orca_game.save_data import DEFAULT_CONTROL_BINDINGS
                self.control_bindings = {p: dict(v) for p, v in DEFAULT_CONTROL_BINDINGS.items()}
                self.profile_name = "Test"
                self.profile_title = "Ocean Explorer"
                self.profile_palette = "classic"
                self.trail_style = "none"
                self.victory_effect = "bubbles"
                self.palette = "ocean"
                self.custom_run_active = False
                self.save_notice = ""
                self.resume_available = False
    
            def set_custom_level_entries(self, entries):
                self.entries = entries
    
            def restore_progress(self, progress):
                self.restored = progress
    
            def draw(self, screen, game):
                pass
    
        class FakeAudio:
            def __init__(self, **kwargs):
                pass
            def start_stage(self, game): pass
            def stop_music(self): pass
            def set_music_enabled(self, enabled): pass
          
```

### FAILED: tests.test_wp7_engine_hardening :: test_custom_boss_waits_for_arena_entry_for_reach_exit_and_defeat_boss

- Where: `tests.test_wp7_engine_hardening`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'campaign_root_objects'

```
def test_custom_boss_waits_for_arena_entry_for_reach_exit_and_defeat_boss():
        from orca_game.custom_level import to_campaign_level
        from orca_game.game import Game
    
        for objective in ({"type": "reach_exit"}, {"type": "defeat_boss"}):
            document = _custom_boss_document(objective)
            document["enemies"][0]["platform"] = "start-floor"
            document["platforms"] = [{
                "id": "start-floor", "x": 0, "y": 480, "w": 600, "h": 80,
                "one_way": False, "angle": 0,
            }, {
                "id": "boss-floor", "x": 1200, "y": 480, "w": 3600, "h": 80,
                "one_way": False, "angle": 0,
            }]
>           game = Game(
                custom_level=to_campaign_level(document),
                custom_objective=objective,
            )

tests/test_wp7_engine_hardening.py:438: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:132: in __init__
    CustomLevelPuzzle(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7e56ce01d4c0>, objective = {'type': 'reach_exit'}
collectibles = (Collectible(id='badge-a', kind='badge', x=500.0, y=400.0, power_up=None), Collectible(id='power-a', kind='powerup', x=600.0, y=400.0, power_up='sea-berry')), enemy_count = 1
devices = (), movable_object_ids = (), echo_surfaces = (), sonar_range = 800.0, light_network = None, ecosystem_fields = (), current_zones = (), kelp_fields = (), predator_prey = None

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = dict(runtime) if isinstance(runtime, Mapping) else {}
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.
```

## Slowest tests

- 4.04s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.35s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.67s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]
- 1.51s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 0.79s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels

