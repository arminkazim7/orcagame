# Pygame editor architecture

The editor is split at the boundary between document/editing logic and the interactive
Pygame shell:

- `editor/model.py` owns the versioned document factory, stable object IDs, and
  selection state. It has no Pygame dependency.
- `editor/commands.py` owns bounded snapshot undo/redo history. It has no Pygame
  dependency and retains 250 undo steps.
- `editor/geometry.py` owns coordinate transforms, snapping, hit-testing, object
  bounds, and resize handles. It uses Pygame's value-only `Rect` type, but never
  initializes or opens a display.
- `editor/validation_panel.py` formats validation issues for the inspector without
  creating UI surfaces or opening a display.
- `editor/widgets.py` owns small, deterministic layout/value helpers.
- `editor/app.py` remains the event loop, drawing, dialog, and inspector controller.
  It is still larger than 1,200 lines because those presentation paths share extensive
  mutable interaction state; moving them wholesale would create broad cross-module
  coupling and raise behaviour-regression risk. The document, history, geometry,
  validation presentation, and widget calculations have been extracted and are
  directly testable without a display.

`Editor(path, create_window=False)` initializes the real editor model and interaction
state without calling `pygame.init()` or `pygame.display.set_mode()`. Interactive
launches keep the default `create_window=True` behaviour.
