"""Editor text-entry, import and modal-dialog controller.

Requirements: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005.
"""
from __future__ import annotations

# Shared editor state remains on Editor; these mixins isolate cohesive workflows.
from .shared import *  # noqa: F401,F403


class EditorDialogsMixin:
    @lru_cache(maxsize=1)
    def _campaign_import_summaries(self) -> list[dict[str, str]]:
        """Describe all importable campaign levels and mechanic handling."""
        summaries = []
        for number in range(1, 22):
            document = from_campaign_level(create_campaign_level(number))
            authored = document.get("authored_puzzle", {})
            devices = authored.get("devices", []) if isinstance(authored, dict) else []
            provenance = document.get("campaign_provenance", {})
            fingerprint = "source fingerprint recorded" if provenance.get("level_module_sha256") else "no source fingerprint"
            preserved = f"{len(devices)} authored puzzle devices; typed campaign data; {fingerprint}"
            editable = (
                f"{len(document.get('platforms', []))} platforms, "
                f"{len(document.get('enemies', []))} enemies, "
                f"{len(document.get('hazards', []))} hazards, "
                f"{len(document.get('collectibles', []))} collectibles"
            )
            summaries.append({
                "name": str(document.get("name", f"Level {number}")),
                "realm": str(document.get("realm", "unknown")),
                "preserved": preserved,
                "editable": editable,
            })
        return summaries

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if not value and mode == "open" and self.browser_entries:
            value = self.browser_entries[self.browser_index]
        if not value and mode not in {"recover", "property_text", "level_text", "import"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                self.recover_selected()
            elif mode == "property":
                self._apply_property(value)
            elif mode == "property_text":
                if not self.selected or not self.dialog_field:
                    raise ValueError("Select an object before editing a text property.")
                key, index = self.selected
                item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
                if not isinstance(item, dict) or not isinstance(item.get(self.dialog_field), str):
                    raise ValueError("The selected text property is no longer available.")
                self.snapshot()
                item[self.dialog_field] = value
                self.message = f"Updated {self.dialog_field}"
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "level_text":
                if self.dialog_field not in {"name", "author", "description", "realm"}:
                    raise ValueError("Unknown level text field.")
                self.snapshot()
                self.doc[self.dialog_field] = value
                self.message = f"Updated level {self.dialog_field}"
            elif mode == "import":
                number = self.import_index + 1
                self.snapshot()
                self.doc = normalize_document(from_campaign_level(create_campaign_level(number)))
                self.path = None
                self._reset_recovery_for_document(None)
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported level {number}; original mechanics source preserved"
            elif mode == "rename":
                if Path(value).name != value or "/" in value or "\\" in value: raise ValueError("Use a filename without folder paths.")
                name = value if value.endswith(".orcalevel.json") else value + ".orcalevel.json"
                directory = Path(__file__).resolve().parents[2] / "custom_levels"
                source = directory / self.browser_entries[self.browser_index]
                destination = directory / name
                if destination.exists() and destination != source: raise ValueError("That filename already exists.")
                source.rename(destination)
                self.browser_thumbnail_cache.pop(source.name, None)
                self.browser_entries[self.browser_index] = name
                if self.path == source: self.path = destination
                self.message = f"Renamed to {name}"
            elif mode == "recovery_cleanup_confirm":
                if value.lower().startswith("y"): self.cleanup_recovery_files(30)
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "recovery_delete_confirm":
                if value.lower().startswith("y") and self.recovery_candidates:
                    target = self.recovery_candidates[self.recovery_index]
                    target.unlink(missing_ok=True)
                    self.recovery_candidates = self._find_recovery_files()
                    self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
                    self.message = f"Deleted recovery copy {target.name}"
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "delete_confirm":
                if value.lower().startswith("y") and self.browser_entries:
                    directory = Path(__file__).resolve().parents[2] / "custom_levels"
                    target = directory / self.browser_entries[self.browser_index]
                    target.unlink(missing_ok=True)
                    self.browser_thumbnail_cache.pop(target.name, None)
                    if self.path == target: self.path = None
                    self.browser_entries.pop(self.browser_index)
                    self.browser_index = max(0, min(self.browser_index, len(self.browser_entries)-1))
                    self.message = f"Deleted {target.name}"
            else:
                name = value
                if Path(name).name != name or "/" in name or "\\" in name or name in {".", ".."}:
                    raise ValueError("Use a filename without folder paths.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = Path(__file__).resolve().parents[2] / "custom_levels" / name
                if mode == "save":
                    save_level(path, self.doc)
                    self.browser_thumbnail_cache.pop(path.name, None)
                    self.recovery_path.unlink(missing_ok=True)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    if self.pending_action and self.save_then_continue:
                        self.save_then_continue = False
                        self._perform_pending_action()
                elif mode == "open":
                    if self.dirty:
                        self.pending_action = ("open", str(path))
                        self.dialog = "unsaved"
                        self.dialog_text = "S Save · D Discard · C Cancel"
                        return
                    self.doc = load_level(path)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.selected = None
                    self.selected_items.clear()
                    self.undo.clear()
                    self.redo.clear()
                    self.dirty = False
                    self.message = f"Opened {path.name}"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""
        self.dialog_field = ""
        self.dialog_anchor = None
        pygame.key.stop_text_input()

    def _begin_text_dialog(self, mode: str, value: str, field: str = "") -> None:
        self.dialog = mode
        self.dialog_text = value
        self.dialog_field = field
        self.dialog_cursor = len(value)
        self.dialog_anchor = None
        pygame.key.start_text_input()

    def _dialog_selection(self) -> tuple[int, int]:
        if self.dialog_anchor is None:
            return self.dialog_cursor, self.dialog_cursor
        return min(self.dialog_cursor, self.dialog_anchor), max(self.dialog_cursor, self.dialog_anchor)

    def _dialog_insert_text(self, value: str) -> None:
        if not value:
            return
        start, end = self._dialog_selection()
        self.dialog_text = self.dialog_text[:start] + value + self.dialog_text[end:]
        self.dialog_cursor = start + len(value)
        self.dialog_anchor = None

    def _dialog_delete_selection(self) -> bool:
        start, end = self._dialog_selection()
        if start == end:
            return False
        self.dialog_text = self.dialog_text[:start] + self.dialog_text[end:]
        self.dialog_cursor = start
        self.dialog_anchor = None
        return True

    def _dialog_clipboard(self, *, write: bool = False) -> str:
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            if write:
                start, end = self._dialog_selection()
                value = self.dialog_text[start:end]
                pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8") + b"\\0")
                return value
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if isinstance(raw, bytes):
                return raw.split(b"\\0", 1)[0].decode("utf-8", errors="replace")
        except (pygame.error, AttributeError, OSError):
            return ""
        return ""

    def _dialog_key(self, event: pygame.event.Event) -> bool:
        mods = event.mod
        shift = bool(mods & pygame.KMOD_SHIFT)
        control = bool(mods & pygame.KMOD_CTRL)
        if control and event.key == pygame.K_a:
            self.dialog_anchor = 0
            self.dialog_cursor = len(self.dialog_text)
        elif control and event.key == pygame.K_c:
            self._dialog_clipboard(write=True)
        elif control and event.key == pygame.K_x:
            self._dialog_clipboard(write=True)
            self._dialog_delete_selection()
        elif control and event.key == pygame.K_v:
            self._dialog_insert_text(self._dialog_clipboard())
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
            if self.dialog_anchor is None and shift:
                self.dialog_anchor = self.dialog_cursor
            if event.key == pygame.K_LEFT:
                self.dialog_cursor = max(0, self.dialog_cursor - (1 if shift or self.dialog_cursor == 0 else 1))
            elif event.key == pygame.K_RIGHT:
                self.dialog_cursor = min(len(self.dialog_text), self.dialog_cursor + 1)
            elif event.key == pygame.K_HOME:
                self.dialog_cursor = 0
            else:
                self.dialog_cursor = len(self.dialog_text)
            if not shift:
                self.dialog_anchor = None
        elif event.key == pygame.K_BACKSPACE:
            if not self._dialog_delete_selection() and self.dialog_cursor:
                self.dialog_text = self.dialog_text[:self.dialog_cursor-1] + self.dialog_text[self.dialog_cursor:]
                self.dialog_cursor -= 1
        elif event.key == pygame.K_DELETE:
            if not self._dialog_delete_selection() and self.dialog_cursor < len(self.dialog_text):
                self.dialog_text = self.dialog_text[:self.dialog_cursor] + self.dialog_text[self.dialog_cursor+1:]
        elif event.key == pygame.K_TAB and self.dialog in {"level_text"}:
            fields = ("name", "author", "description", "realm")
            if self.dialog_field in fields and self.dialog_text != str(self.doc.get(self.dialog_field, "")):
                self.snapshot()
                self.doc[self.dialog_field] = self.dialog_text
                self.message = f"Updated level {self.dialog_field}"
            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)
            self.dialog_field = fields[index]
            self.dialog_text = str(self.doc.get(self.dialog_field, ""))
            self.dialog_cursor = len(self.dialog_text)
            self.dialog_anchor = None
        else:
            return False
        return True

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = "id" if key == "boss" else next(
            (name for name in ("label", "name", "description", "kind", "type", "id")
             if isinstance(item.get(name), str)),
            next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                  if name in item), None),
        )
        if field:
            if isinstance(item.get(field), str):
                self._begin_text_dialog("property_text", str(item[field]), field)
            else:
                self.dialog = "property"
                self.dialog_text = f"{field}="

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 430 if self.dialog == "import" else 360 if self.dialog == "open" else 340 if self.dialog in {"recover", "delete_references"} else 180 if self.dialog in {"unsaved", "rename", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open custom level · ↑/↓ choose · Enter open · type a filename" if self.dialog == "open" else (
            "Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "unsaved" else
            "Rename selected level · Enter confirms" if self.dialog == "rename" else
            "Delete selected level? Type yes and press Enter" if self.dialog == "delete_confirm" else
            "Referenced objects · D detach and delete · C cancel" if self.dialog == "delete_references" else
            "Delete this recovery copy? Type yes and press Enter" if self.dialog == "recovery_delete_confirm" else
            "Remove recovery copies older than 30 days? Type yes" if self.dialog == "recovery_cleanup_confirm" else
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        ))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "import":
            summaries = self._campaign_import_summaries()
            visible_start = max(0, min(self.import_index - 8, 20))
            for row, index in enumerate(range(visible_start, min(21, visible_start + 16))):
                item = summaries[index]
                colour = (255, 225, 145) if index == self.import_index else (210, 225, 235)
                marker = "› " if index == self.import_index else "  "
                line = f"{marker}{index + 1:02d}. {item['realm']} · {item['name']}"
                row_rect = pygame.Rect(rect.x+18, rect.y+44+row*16, rect.width-36, 16)
                if index == self.import_index:
                    pygame.draw.rect(self.screen, (95, 145, 170), row_rect, 1, border_radius=2)
                self.screen.blit(self.small.render(line[:62], True, colour), (rect.x+22, rect.y+48+row*16))
            selected = summaries[self.import_index]
            self.screen.blit(self.small.render(f"Preserved: {selected['preserved'][:62]}", True, (255, 205, 130)), (rect.x+22, rect.bottom-74))
            self.screen.blit(self.small.render(f"Editable now: {selected['editable'][:62]}", True, (155, 225, 195)), (rect.x+22, rect.bottom-56))
        elif self.dialog == "open":
            for visible_index, name in enumerate(self.browser_entries[self.browser_scroll:self.browser_scroll+10]):
                index = self.browser_scroll+visible_index
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:35], True, colour), (rect.x+22, rect.y+52+visible_index*22))
            if self.browser_entries:
                self._draw_level_thumbnail(self.browser_entries[self.browser_index], pygame.Rect(rect.x+270,rect.y+52,210,145))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        elif self.dialog == "delete_references":
            for index, dependent in enumerate(self.pending_delete_dependents[:8]):
                self.screen.blit(self.small.render(dependent[:62], True, (255, 210, 145)),
                                 (rect.x+22, rect.y+52+index*22))
        elif self.dialog == "recover":
            for index, candidate in enumerate(self.recovery_candidates[:8]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(candidate.name[:58], True, colour), (rect.x+22, rect.y+52+index*24))
            if not self.recovery_candidates:
                self.screen.blit(self.small.render("No recovery files were found.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
            self.screen.blit(self.small.render("Delete removes one · C cleans copies older than 30 days",True,(190,205,215)),(rect.x+22,rect.y+265))
        input_modes = {"save", "open", "rename", "delete_confirm", "recovery_delete_confirm", "recovery_cleanup_confirm", "property", "level", "property_text", "level_text"}
        if self.dialog in input_modes:
            input_rect = pygame.Rect(rect.x+18, rect.bottom-54, rect.width-36, 36)
            pygame.draw.rect(self.screen, (10, 18, 29), input_rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 218, 92), input_rect, 2, border_radius=4)
            label = f"{self.dialog_field}: " if self.dialog in {"property_text", "level_text"} else ""
            prefix = self.font.render(label, True, (180, 205, 220))
            self.screen.blit(prefix, (rect.x+26, rect.bottom-46))
            start, end = self._dialog_selection()
            text_surface = self.font.render(self.dialog_text, True, (255,255,255))
            if end > start:
                left = self.font.size(self.dialog_text[:start])[0]
                width = max(2, self.font.size(self.dialog_text[start:end])[0])
                pygame.draw.rect(self.screen, (55, 105, 145), (rect.x+26+prefix.get_width()+left, rect.bottom-46, width, 22))
            self.screen.blit(text_surface, (rect.x+26+prefix.get_width(), rect.bottom-46))
            caret_x = rect.x+26+prefix.get_width()+self.font.size(self.dialog_text[:self.dialog_cursor])[0]
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, rect.bottom-48), (caret_x, rect.bottom-28), 2)
        if self.dialog in {"property_text", "level_text"}:
            hint = "Ctrl+A select · Ctrl+C/X/V copy/cut/paste · Shift+arrows select · Tab changes level field"
            self.screen.blit(self.small.render(hint, True, (175, 205, 220)), (rect.x+20, rect.bottom-78))
