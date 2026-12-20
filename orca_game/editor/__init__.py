"""Interactive Pygame custom-level editor."""

from .app import Editor, main, main_async
from .predator_prey_inspector import install_predator_prey_inspector
from .typed_collections import install_typed_collection_inspector

install_predator_prey_inspector(Editor)
install_typed_collection_inspector(Editor)

__all__ = ["Editor", "main", "main_async"]
