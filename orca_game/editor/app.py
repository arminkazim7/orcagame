"""Mouse-and-keyboard level editor shell for custom Orca levels.

Requirements: OG-EDITOR-REQ-001, OG-EDITOR-REQ-002, OG-EDITOR-REQ-003, OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-006, OG-EDITOR-REQ-007, OG-EDITOR-REQ-008, OG-EDITOR-REQ-009, OG-EDITOR-REQ-010, OG-EDITOR-REQ-011, OG-EDITOR-REQ-012, OG-EDITOR-REQ-013, OG-EDITOR-REQ-014, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016, OG-EDITOR-REQ-017.
"""
from __future__ import annotations

from .shared import *  # noqa: F401,F403
from .rendering import EditorRenderingMixin
from .inspector import EditorInspectorMixin
from .dialogs import EditorDialogsMixin
from .menus import EditorMenusMixin
from .editing import EditorEditingMixin
from .accessibility import EditorAccessibilityMixin
from .events import EditorEventMixin
from .recovery import EditorRecoveryMixin
from .palette import EditorPaletteMixin
from .lifecycle import EditorLifecycleMixin


class Editor(
    EditorRenderingMixin, EditorInspectorMixin, EditorDialogsMixin,
    EditorMenusMixin, EditorEditingMixin, EditorAccessibilityMixin,
    EditorEventMixin, EditorRecoveryMixin, EditorPaletteMixin,
    EditorLifecycleMixin,
):
    def __init__(self, path: str | None = None, *, create_window: bool = True) -> None:
        """Create editor state; create_window=False keeps construction headless."""
        self._owns_pygame = bool(create_window)
        self._init_state(path)
        if create_window:
            self._init_window()

    def _init_state(self, path: str | None = None) -> None:
        """Initialise document and interaction state without opening a display."""
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = None
        self.clock = None
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 17)
        self.settings_path = self._recovery_directory() / ".editor-settings.json"
        self.editor_settings = self._load_editor_settings()
        self.narration_enabled = bool(self.editor_settings.get("screen_reader", False))
        from ..narration import Narrator
        self.narrator = Narrator(enabled=self.narration_enabled)
        self.ui_scale = self._load_ui_scale()
        if self.ui_scale != 1.0:
            self.font = pygame.font.Font(None, round(22 * self.ui_scale))
            self.small = pygame.font.Font(None, round(17 * self.ui_scale))
        self.model = EditorModel(normalize_document(load_level(path) if path else model_new_document()))
        self.path = Path(path) if path else None
        self.tool = "select"
        self.palette_scroll = 0
        self.icon_cache: dict[str, pygame.Surface] = {}
        self.enemy_preview_cache: dict[str, pygame.Surface | None] = {}
        self.boss_preview_cache: dict[str, pygame.Surface | None] = {}
        from ..enemy_sprites import EnemySpriteSheets
        from ..boss_sprites import BossSpriteSheets
        self.enemy_sprite_loader = EnemySpriteSheets()
        self.boss_sprite_loader = BossSpriteSheets()
        self.clipboard: list[tuple[str, dict]] = []
        self.palette_group = 0
        self.palette_focus_tool: str | None = None
        self.palette_search = ""
        self.palette_search_focus = False
        self.hovered_tool: str | None = None
        self.hover_started = 0
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.zoom = 1.0
        self.grid = GRID
        self.snap = True
        self.show_grid = True
        self.selected: tuple[str, int] | None = None
        self.selected_items: set[tuple[str, int]] = set()
        self.drag_start: tuple[int, int] | None = None
        self.space_pan_held = False
        self.canvas_scrollbar_drag: tuple[str, int] | None = None
        self.drag_world: tuple[float, float] | None = None
        self.box_start: tuple[float, float] | None = None
        self.box_end: tuple[float, float] | None = None
        self.placement_start: tuple[float, float] | None = None
        self.placement_end: tuple[float, float] | None = None
        self.resize_state: tuple[tuple[str, int], str, pygame.Rect, tuple[float, float]] | None = None
        self.resize_snapshotted = False
        self.light_normal_drag: tuple[int, int] | None = None
        self.show_overlays = False
        self.show_minimap = False
        self.inspector_scroll = 0
        self.inspector_rows: list[dict] = []
        self.inspector_focus_index: int | None = None
        self.inspector_popup: dict | None = None
        self.inspector_popup_rect: pygame.Rect | None = None
        self.pending_delete_targets: set[tuple[str, int]] = set()
        self.pending_delete_dependents: list[str] = []
        self.inspector_drag: tuple[str, int, float] | None = None
        self.inspector_drag_snapshotted = False
        self.history = EditorHistory(limit=250)
        self.undo = self.history.undo
        self.redo = self.history.redo
        self.dirty = False
        self.dialog = ""
        self.dialog_text = ""
        self.dialog_cursor = 0
        self.dialog_anchor: int | None = None
        self.dialog_field = ""
        self.import_index = 0
        self.pending_action: tuple[str, str | None] | None = None
        self.save_then_continue = False
        self.browser_entries: list[str] = []
        self.browser_index = 0
        self.browser_scroll = 0
        self.browser_thumbnail_cache: dict[str, tuple[pygame.Surface, str, str]] = {}
        self.message = "Ctrl+S save · Ctrl+O open · F1 help"
        self.cursor_world = (80.0, 432.0)
        self.help_open = False
        self.menu_open: str | None = None
        self.menu_index = 0
        self.context_open = False
        self.context_pos = (0, 0)
        self.context_index = 0
        self.layer_panel_open = False
        self.layer_focus_index: int | None = None
        self.layer_rows: list[tuple[pygame.Rect, str, int]] = []
        self.layer_drag: tuple[str, int] | None = None
        self.layer_drop_index: int | None = None
        self.layer_drop_target: tuple[str, int] | None = None
        self.layer_scroll = 0
        self.validation_visible = True
        self.boss_fix_rect: pygame.Rect | None = None
        self.autosave_elapsed = 0.0
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(self.path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0
        if self.recovery_candidates:
            self.dialog = "recover"
        self.fatal_error: str | None = None
        self.running = True
        if self.narration_enabled:
            self._announce_editor_focus()

    def _init_window(self) -> None:
        """Create the interactive Pygame window and frame clock."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")
        self.clock = pygame.time.Clock()

    @property
    def doc(self) -> dict:
        return self.model.document

    @doc.setter
    def doc(self, value: dict) -> None:
        # Tests and editor integrations sometimes construct a lightweight Editor
        # with __new__; keep the public document property safe in that case.
        if not hasattr(self, "model"):
            self.model = EditorModel(normalize_document(value))
        else:
            self.model.document = value
        if not hasattr(self, "history"):
            self.history = EditorHistory(limit=250)
            self.undo = self.history.undo
            self.redo = self.history.redo

    @property
    def selected(self):
        return self.model.selected

    @selected.setter
    def selected(self, value) -> None:
        self.model.selected = value

    @property
    def selected_items(self) -> set[tuple[str, int]]:
        return self.model.selected_items

    @selected_items.setter
    def selected_items(self, value: set[tuple[str, int]]) -> None:
        self.model.selected_items = value
    def _required_doc_value(self, key: str):
        """Return a required editor document field or raise a readable file error.

        Required editor fields are width, height, start, exit, platforms,
        background, and theme. Optional collections are accessed with .get()
        and are supplied by normalize_document() when absent.
        """
        if key not in self.doc:
            from ..custom_level import LevelFileError
            raise LevelFileError(f"Required level field {key!r} is missing")
        return self.doc[key]

    def _document_errors(self) -> list:
        """Errors that make the document unsafe to render or edit (malformed data).

        Ordinary design errors (exit unreachable, boss arena too small, ...) are not blocking: they belong in
        the validation panel so the author can keep editing and undo.
        """
        return [
            issue for issue in validate_level(self.doc)
            if issue.severity == "error" and issue.message.startswith("Invalid level document:")
        ]

    def snapshot(self) -> None:
        self.history.push(self.doc)
        # Keep the public undo/redo list aliases coherent when callers replace
        # them while resetting an editor session (tests and recovery flows do).
        self.undo = getattr(self.history, "undo", getattr(self, "undo", []))
        self.redo = getattr(self.history, "redo", getattr(self, "redo", []))
        self.dirty = True

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        try:
            mods = pygame.key.get_mods()
        except pygame.error:
            # Geometry helpers are also used by headless editor tests.
            mods = 0
        free_rotate = bool(self.resize_state and self.resize_state[1] == "rotate" and mods & pygame.KMOD_SHIFT)
        return geometry.world_position(
            pos, zoom=self.zoom, camera_x=self.camera_x, camera_y=self.camera_y,
            sidebar=SIDEBAR, topbar=42, grid=self.grid, snap=self.snap,
            bypass_snap=bool(mods & pygame.KMOD_ALT) or free_rotate,
        )



def main(path: str | None = None) -> None:
    """Launch the blocking desktop editor."""
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


async def main_async(path: str | None = None) -> None:
    """Launch the editor using a cooperative loop (required by Pygbag)."""
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    await Editor(path).run_async()


if __name__ == "__main__":
    main()
