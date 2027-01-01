"""Standalone editor runtime loop and error presentation.

Requirements: OG-EDITOR-REQ-002, OG-EDITOR-REQ-012, OG-EDITOR-REQ-013, OG-EDITOR-REQ-014, OG-EDITOR-REQ-017.
"""
from __future__ import annotations

import asyncio

from .shared import *  # noqa: F401,F403


class EditorLifecycleMixin:
    def _capture_editor_error(self, details: str) -> None:
        """Persist diagnostics and show a recoverable error screen instead of exiting."""
        self.fatal_error = details
        directory = self._recovery_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "editor-errors.log").open("a", encoding="utf-8") as log:
                log.write("\n" + "=" * 72 + "\n" + details + "\n")
        except OSError:
            pass
        try:
            self._write_recovery_copy()
        except (OSError, ValueError, TypeError):
            pass

    def _run_frame(self) -> None:
        """Advance one editor frame; shared by desktop and cooperative browser loops."""
        try:
            dt = self.clock.tick(60) / 1000.0
            if self.fatal_error is not None:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT or (
                        event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE)
                    ):
                        self.running = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                        try:
                            pygame.scrap.init()
                            pygame.scrap.put(pygame.SCRAP_TEXT, self.fatal_error.encode("utf-8"))
                        except pygame.error:
                            pass
                self._draw_error_screen()
                return
            self.autosave_elapsed += dt
            if self.autosave_elapsed >= 60.0 and self.dirty:
                try:
                    self._write_recovery_copy()
                    self.message = f"Autosaved recovery for {self.doc.get('name', 'Untitled')}"
                except (OSError, ValueError) as error:
                    self.message = f"Autosave failed: {error}"
                self.autosave_elapsed = 0.0
            for event in pygame.event.get():
                self.handle(event)
            if self.dirty:
                pygame.display.set_caption("Orca Adventure — Level Editor *")
            else:
                pygame.display.set_caption("Orca Adventure — Level Editor")
            self.draw()
        except Exception:
            self._capture_editor_error(traceback.format_exc())

    def _shutdown(self) -> None:
        """Release shared Pygame resources once, even when close follows a run loop."""
        if getattr(self, "_shutdown_complete", False):
            return
        self._shutdown_complete = True
        try:
            if hasattr(self, "narrator"):
                self.narrator.close()
        finally:
            if getattr(self, "_owns_pygame", False):
                pygame.quit()

    def close(self) -> None:
        """Stop the editor and release its resources; safe to call repeatedly."""
        self.running = False
        self._shutdown()

    def run(self) -> None:
        """Run the traditional blocking desktop event loop."""
        try:
            while self.running:
                self._run_frame()
        finally:
            self._shutdown()

    async def run_async(self) -> None:
        """Run cooperatively so Pygbag can service browser input and rendering."""
        try:
            while self.running:
                self._run_frame()
                # Yield to the browser's event loop every frame. A synchronous
                # Pygame loop prevents the browser from painting or dispatching input.
                await asyncio.sleep(0)
        finally:
            self._shutdown()
