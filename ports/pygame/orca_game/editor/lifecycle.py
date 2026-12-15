"""Standalone editor runtime loop and error presentation."""
from __future__ import annotations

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

    def run(self) -> None:
        while self.running:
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
                    continue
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
        if hasattr(self, "narrator"):
            self.narrator.close()
        pygame.quit()



def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()
