# Pygame editor architecture

The editor separates document state, pure helpers, interaction workflows and the
interactive Pygame shell.

- `editor/model.py` owns the versioned document factory, stable object IDs and
  selection state.
- `editor/commands.py` owns bounded snapshot undo/redo history (250 steps).
- `editor/geometry.py` owns coordinate transforms, snapping, hit-testing, object
  bounds and resize handles.
- `editor/validation_panel.py` and `editor/widgets.py` own deterministic,
  display-independent validation and layout helpers.
- `editor/shared.py` is the dependency and constant boundary shared by the shell
  and its controller mixins. It does not initialize a display.
- `editor/rendering.py` owns the canvas, world, help, thumbnail and error-screen
  rendering methods.
- `editor/inspector.py` owns property editing, inspector navigation, layer
  ordering and inspector/layer-panel rendering.
- `editor/dialogs.py` owns text-entry, campaign-import and modal-dialog flows.
- `editor/menus.py` owns menu/context actions and persisted UI-scale settings.
- `editor/editing.py` owns file workflows, object placement, selection editing,
  reference-safe deletion and play-test actions.
- `editor/app.py` is the compact `Editor` composition root and event-loop shell.
  Its controller mixins preserve the existing `Editor` methods and shared state
  while keeping each workflow in a focused module.

The extracted mixins import shared dependencies from `shared.py`, not from
`app.py`; this avoids a circular import and keeps the composition root as the
public import location.

`Editor(path, create_window=False)` initializes the real editor model and
interaction state without opening a display. Interactive launches retain the
default `create_window=True` behaviour.


The deterministic interaction regression lives in `tests/test_editor_fuzz.py`.
It runs the real window-backed editor under SDL's dummy driver for eight fixed
seeds and 30 events per seed, calling `handle()` and `draw()` for every event.
It bypasses the production `run()` exception guard so an unexpected exception
fails the test rather than being converted to the editor's recovery screen.
