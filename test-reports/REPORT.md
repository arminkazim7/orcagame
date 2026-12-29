# Orca Adventure Pygame port test report

- Generated: 2026-12-29T20:41:04+00:00
- Commit: `3c89053b38b11e870d960280bbe1d106a6bd035a` (`main`)
- Commit subject: t1
- Total: 12  ·  passed 0  ·  failed 0  ·  errors 12  ·  skipped 0
- Result: **FAIL**

## Failures (12)

### ERROR:  :: tests.test_custom_environment

- Where: ``
- Message: collection failure

```
tests\test_custom_environment.py:9: in <module>
    from orca_game.editor.app import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_custom_level

- Where: ``
- Message: collection failure

```
tests\test_custom_level.py:19: in <module>
    from orca_game.editor.app import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_custom_level_catalog

- Where: ``
- Message: collection failure

```
tests\test_custom_level_catalog.py:14: in <module>
    from orca_game.editor.app import new_document
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_acceptance

- Where: ``
- Message: collection failure

```
tests\test_editor_acceptance.py:9: in <module>
    from orca_game.editor.app import Editor, PALETTE
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_accessibility

- Where: ``
- Message: collection failure

```
tests\test_editor_accessibility.py:6: in <module>
    from orca_game.editor.app import new_document
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_architecture

- Where: ``
- Message: collection failure

```
tests\test_editor_architecture.py:5: in <module>
    from orca_game.editor.app import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_browser

- Where: ``
- Message: collection failure

```
tests\test_editor_browser.py:8: in <module>
    from orca_game.editor.app import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_native_profile_authoring

- Where: ``
- Message: collection failure

```
tests\test_editor_native_profile_authoring.py:6: in <module>
    from orca_game.editor import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_predator_prey_inspector

- Where: ``
- Message: collection failure

```
tests\test_editor_predator_prey_inspector.py:6: in <module>
    from orca_game.editor.predator_prey_inspector import _parse_profile_value
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_references

- Where: ``
- Message: collection failure

```
tests\test_editor_references.py:5: in <module>
    from orca_game.editor.app import new_document
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_space_pan

- Where: ``
- Message: collection failure

```
tests\test_editor_space_pan.py:10: in <module>
    from orca_game.editor.app import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

### ERROR:  :: tests.test_editor_typed_collection_inspector

- Where: ``
- Message: collection failure

```
tests\test_editor_typed_collection_inspector.py:9: in <module>
    from orca_game.editor import Editor
orca_game\editor\__init__.py:3: in <module>
    from .app import Editor, main, main_async
orca_game\editor\app.py:4: in <module>
    from .shared import *  # noqa: F401,F403
    ^^^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:95: in <module>
    for kind in _decoration_kinds()
                ^^^^^^^^^^^^^^^^^^^
orca_game\editor\shared.py:40: in _decoration_kinds
    kinds.update(item.kind for item in create_campaign_level(number).decorations)
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1789: in create_campaign_level
    level = _apply_swim_through_campaign_geometry(
orca_game\world.py:373: in _apply_swim_through_campaign_geometry
    floors = campaign_floors(platforms)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:223: in campaign_floors
    platform for platform in level.platforms
                             ^^^^^^^^^^^^^^^
E   AttributeError: 'tuple' object has no attribute 'platforms'
```

