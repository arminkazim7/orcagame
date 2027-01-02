"""Desktop and browser entry point with title, menu and touch flows.

Requirements: OG-APP-001, OG-APP-002, OG-APP-003, OG-APP-004, OG-APP-005, OG-APP-006, OG-APP-007, OG-APP-008.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import sys
from pathlib import Path
import pygame

from .audio import AudioManager, is_christmas_music_date
from .config import (
    AUTOSAVE_INTERVAL_SECONDS, MAX_FRAME_DELTA_SECONDS, TARGET_FPS,
    WINDOW_HEIGHT, WINDOW_WIDTH,
)
from .display_scale import map_event, present
from .game import Game
from .custom_level import LevelFileError, load_level_with_source, to_campaign_level, validate_level
from .custom_level_catalog import scan_custom_levels
from .presentation import CHARACTERS, Presentation
from .renderer import Renderer
from .save_data import (
    PORTABLE_SAVE_MAX_BYTES, SaveDataStore, create_portable_save, parse_portable_save,
)
from .save_transfer import (
    add_browser_upload_listener, download_browser_text, is_browser,
    open_import_picker, pick_desktop_export_path, pick_desktop_import_text,
    write_desktop_export,
)
from .resume_data import (
    CustomResumeDataStore, ResumeDataStore, restore_custom_game,
    restore_game, snapshot_custom_game, snapshot_game,
)
from .import_transaction import commit_import_stores
from .narration import Narrator
from .controls import normalize_key_name

def create_custom_level_game(path: str | Path) -> Game:
    """Load and validate a custom level before constructing its isolated runtime."""
    document, source_bytes = load_level_with_source(path)
    errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
    if errors:
        raise LevelFileError("; ".join(errors))
    game = Game(
        custom_level=to_campaign_level(document),
        custom_objective=document.get("objective", {"type": "reach_exit"}),
    )
    # Bind the checkpoint to the exact source bytes. Editing/replacing the level
    # invalidates its old run state instead of applying stale coordinates.
    game.custom_resume_id = hashlib.sha256(source_bytes).hexdigest()
    game.custom_resume_path = Path(str(path) + ".resume.json")
    return game


def _commit_campaign_import_stores(
    save_store, resume_store, progress, resume, *, clear_resume: bool, custom_mode: bool,
) -> bool:
    """Keep portable-save imports out of campaign stores during custom runs."""
    if custom_mode:
        return False
    commit_import_stores(
        save_store, resume_store, progress, resume, clear_resume=clear_resume,
    )
    return True


def _configure_game_bindings(game: Game, control_bindings: dict) -> None:
    """Apply control changes only when the configured mapping actually differs."""
    for input_state, player in (
        (game.input, "player1"),
        (game.partner_input, "player2"),
    ):
        requested = control_bindings[player]
        normalized = {
            action: normalize_key_name(key) for action, key in requested.items()
        }
        if input_state.bindings != normalized:
            input_state.configure_bindings(requested)


def _save_campaign_progress(save_store, presentation: Presentation, custom_mode: bool) -> bool:
    """Never write profile/progression data while a user-authored level is active."""
    if custom_mode:
        return False
    return save_store.save_if_changed(presentation.export_progress())


def _save_campaign_resume(resume_store, game: Game | None, custom_mode: bool) -> bool:
    """Never snapshot a custom run into the campaign resume slot."""
    if (custom_mode or game is None or game.level_complete
            or getattr(game, "is_tide_trial", False)
            or getattr(game, "is_boss_mode", False)):
        return False
    return resume_store.save_if_changed(snapshot_game(game))



def _save_custom_resume(resume_store, game: Game | None) -> bool:
    if (resume_store is None or game is None or game.level_complete
            or not getattr(game, "is_custom", False)):
        return False
    return resume_store.save_if_changed(
        snapshot_custom_game(game, game.custom_resume_id)
    )


def _apply_presentation_profile(game: Game, presentation: Presentation) -> None:
    """Apply the current profile and accessibility options to a live game."""
    game.profile_name = presentation.profile_name
    game.profile_title = presentation.profile_title
    game.profile_palette = presentation.profile_palette
    game.trail_style = presentation.trail_style
    game.victory_effect = presentation.victory_effect
    game.accessibility = {**presentation.options, "palette": presentation.palette}


def _build_campaign_game(snapshot: dict) -> Game:
    """Construct and restore campaign gameplay state without presentation side effects."""
    game = Game(
        level_number=snapshot["level"],
        difficulty=snapshot["difficulty"],
        bonus_stage=snapshot["bonus_stage"],
        coop=snapshot["coop"],
    )
    restore_game(game, snapshot)
    return game


def _restore_campaign_resume(snapshot: dict, presentation: Presentation) -> Game:
    """Rebuild a campaign game from its resume snapshot and apply the active profile."""
    game = _build_campaign_game(snapshot)
    _apply_presentation_profile(game, presentation)
    presentation.mode = "playing"
    presentation._last_deaths = game.deaths
    return game


def _function_key_code(number: int) -> int:
    """Return SDL's keycode for F1–F21, including the F13 scancode gap."""
    existing = getattr(pygame, f"K_F{number}", None)
    if existing is not None:
        return int(existing)
    scancode = 57 + number if number <= 12 else 91 + number
    return (1 << 30) | scancode


LEVEL_KEYS = {
    _function_key_code(number): number
    for number in range(1, 22)
}
ECHO_KEYS = {
    pygame.K_b: 1, pygame.K_n: 2, pygame.K_m: 3,
    pygame.K_g: 4, pygame.K_h: 5, pygame.K_j: 6, pygame.K_k: 7,
}

DEV_SHORTCUTS_ENV = "ORCAGAME_ENABLE_DEV_SHORTCUTS"
LOGGER = logging.getLogger(__name__)


def parse_level_argument(argv) -> str | None:
    """Parse the optional custom-level path shared by both Python entry points."""
    arguments = list(argv)
    if "--level" not in arguments:
        return None
    index = arguments.index("--level")
    if index + 1 >= len(arguments) or arguments[index + 1].startswith("--"):
        raise SystemExit("Usage: py main.py --level path/to/level.orcalevel.json")
    return arguments[index + 1]


def solo_character_shortcut(event, game: Game) -> str | None:
    """Resolve an unbound 1–4 character shortcut during solo play."""
    if getattr(event, "type", None) != pygame.KEYDOWN or game.partner is not None:
        return None
    index = event.key - pygame.K_1
    if not 0 <= index < len(CHARACTERS):
        return None
    if pygame.key.name(event.key).casefold() in game.input.bindings.values():
        return None
    return CHARACTERS[index]


def _development_shortcuts_enabled(environ=None, *, platform: str | None = None) -> bool:
    """Enable direct stage shortcuts only by explicit desktop development opt-in."""
    values = os.environ if environ is None else environ
    runtime_platform = sys.platform if platform is None else platform
    requested = str(values.get(DEV_SHORTCUTS_ENV, "")).strip().casefold()
    return runtime_platform != "emscripten" and requested in {"1", "true", "yes", "on"}


def _development_shortcut_target(event, *, custom_mode: bool, enabled: bool):
    """Return a debug stage target only for enabled desktop campaign runs."""
    if not enabled or custom_mode or getattr(event, "type", None) != pygame.KEYDOWN:
        return None
    if event.key in LEVEL_KEYS:
        return ("campaign", LEVEL_KEYS[event.key])
    if event.key in ECHO_KEYS and getattr(event, "mod", 0) & pygame.KMOD_CTRL:
        return ("echo", ECHO_KEYS[event.key])
    return None


def _narration_signature(presentation: Presentation, game: Game | None) -> tuple:
    """Cheaply identify UI/game state changes before building spoken text."""
    return (
        presentation.mode, presentation.save_notice, presentation.profile_name,
        presentation.profile_title, presentation.selected_level,
        presentation.custom_level_index, presentation.orcalord_notice_pending,
        presentation.options.get("screen_reader", False),
        getattr(game, "status_message", ""),
        getattr(game, "score", None), getattr(game, "deaths", None),
        getattr(game, "level_complete", None),
        getattr(game, "world", None).number if game is not None else None,
    )


def _routes_gameplay_keydown(event, previous_mode: str, current_mode: str, game) -> bool:
    """Only deliver key presses that began while an active game was already running."""
    return (
        getattr(event, "type", None) == pygame.KEYDOWN
        and previous_mode == "playing"
        and current_mode == "playing"
        and game is not None
    )

# Menus draw on a plain backdrop so the live level and its HUD never bleed through the text.
MENU_MODES = frozenset(("title", "atlas", "custom_levels", "briefing", "worlds", "stages", "tides", "character", "options", "controls", "touch_layout", "journal"))


class AppController:
    """Own application state transitions and frame orchestration.

    SDL window creation, event polling and final display presentation stay in
    the bootstrap; event routing, update/audio timing, drawing and persistence
    are controller operations with injectable runtime dependencies.
    """

    def __init__(self, presentation, resume_store, custom_levels_directory, *, file_picker=None):
        self.presentation = presentation
        self.resume_store = resume_store
        self.custom_levels_directory = Path(custom_levels_directory)
        self.file_picker = file_picker or {}
        self.game: Game | None = None
        self.custom_mode = False
        self.custom_resume_store = None
        self.resume_snapshot = None
        self.resume_save_elapsed = 0.0
        self.pending_import_source: str | None = None
        self.browser_import_pending = False
        self.audio_game: Game | None = None
        self.last_announcement = ""
        self.last_narration_signature = None
        self.narrator_failure_reported = False

    def apply_import(self, source: str, game: Game | None, resume_snapshot, save_store):
        """Validate and atomically apply a portable save to campaign state."""
        if self.custom_mode:
            self.presentation.save_notice = "Save import is unavailable during a custom level."
            return game, resume_snapshot
        try:
            progress, imported_resume, source_kind = parse_portable_save(source)
            conversion_note = None
            if source_kind.startswith("JavaScript"):
                from .javascript_live_import import convert_javascript_live_save
                imported_resume, conversion_note = convert_javascript_live_save(source, progress)

            imported_game = (
                _build_campaign_game(imported_resume)
                if imported_resume is not None else None
            )
            clear_resume = source_kind == "Pygame transfer" and imported_resume is None
            if not _commit_campaign_import_stores(
                save_store, self.resume_store, progress, imported_resume,
                clear_resume=clear_resume, custom_mode=self.custom_mode,
            ):
                self.presentation.save_notice = "Save import is unavailable during a custom level."
                return game, resume_snapshot
            self.presentation.restore_progress(progress)
            if clear_resume:
                resume_snapshot = None
                self.presentation.resume_available = False
            elif imported_resume is not None:
                if game is not None:
                    game.stop()
                game = imported_game
                _apply_presentation_profile(game, self.presentation)
                self.presentation.mode = "playing"
                self.presentation._last_deaths = game.deaths
                resume_snapshot = None
                self.presentation.resume_available = False
            self.game = game
            self.resume_snapshot = resume_snapshot
            self.presentation.save_notice = conversion_note or "Save imported."
        except (OSError, ValueError, TypeError, KeyError) as error:
            self.presentation.save_notice = "Import failed: " + str(error)
        except Exception:
            LOGGER.exception("Unexpected error while importing a portable save")
            self.presentation.save_notice = "Import failed: an unexpected error occurred. See the application log."
        return game, resume_snapshot

    def export_save(self, game: Game | None, resume_snapshot) -> None:
        """Build and export a portable campaign save."""
        try:
            active_resume = (
                snapshot_game(game)
                if (
                    game is not None
                    and not game.level_complete
                    and not getattr(game, "is_tide_trial", False)
                    and not getattr(game, "is_boss_mode", False)
                )
                else resume_snapshot
            )
            payload = create_portable_save(self.presentation.export_progress(), active_resume)
            serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
            if len(serialized.encode("utf-8")) > PORTABLE_SAVE_MAX_BYTES:
                raise ValueError("Portable save exceeds the 1 MB transfer limit.")
            if self.file_picker.get("is_browser", is_browser)():
                filename = self.file_picker.get("download_browser_text", download_browser_text)(serialized)
                self.presentation.save_notice = "Save exported: " + filename
            else:
                path = self.file_picker.get("pick_desktop_export_path", pick_desktop_export_path)()
                if path is not None:
                    self.file_picker.get("write_desktop_export", write_desktop_export)(path, serialized)
                    self.presentation.save_notice = "Save exported: " + path.name
        except (OSError, ValueError, TypeError, KeyError) as error:
            self.presentation.save_notice = "Export failed: " + str(error)
        except Exception:
            LOGGER.exception("Unexpected error while exporting a portable save")
            self.presentation.save_notice = "Export failed: an unexpected error occurred. See the application log."

    def update_frame(self, game: Game | None, dt: float, save_store) -> None:
        """Advance campaign/custom autosave state after the active game update."""
        if game is None or self.presentation.mode != "playing":
            return
        if self.custom_mode:
            if game.level_complete:
                if self.custom_resume_store is not None:
                    self.custom_resume_store.clear()
                self.presentation.mode = "victory"
                self.presentation.save_notice = (
                    "Custom level complete · no campaign progress was changed"
                )
            else:
                self.resume_save_elapsed += dt
                if self.resume_save_elapsed >= AUTOSAVE_INTERVAL_SECONDS:
                    if not _save_custom_resume(self.custom_resume_store, game):
                        if self.custom_resume_store is not None and self.custom_resume_store.last_error:
                            self.presentation.save_notice = (
                                "Custom resume warning: " + self.custom_resume_store.last_error
                            )
                    self.resume_save_elapsed = 0.0
            return

        self.presentation.observe(game)
        self.resume_save_elapsed += dt
        if game.level_complete:
            if not getattr(game, "is_boss_mode", False):
                self.resume_store.clear()
                self.resume_snapshot = None
                self.presentation.resume_available = False
        elif self.resume_save_elapsed >= AUTOSAVE_INTERVAL_SECONDS:
            _save_campaign_resume(self.resume_store, game, self.custom_mode)
            self.resume_save_elapsed = 0.0
        if save_store.last_error:
            self.presentation.save_notice = "Save warning: " + save_store.last_error

    def start_custom_run(self, requested_path: str, game: Game | None, resume_snapshot=None):
        """Validate and enter a custom run, preserving the campaign checkpoint."""
        self.resume_snapshot = resume_snapshot
        try:
            candidate_game = create_custom_level_game(requested_path)
            candidate_store = CustomResumeDataStore(
                candidate_game.custom_resume_path, candidate_game.custom_resume_id
            )
            custom_snapshot = candidate_store.load()
            if custom_snapshot is not None:
                restore_custom_game(
                    candidate_game, custom_snapshot, candidate_game.custom_resume_id
                )
                self.presentation.save_notice = "Custom level progress restored."
            elif candidate_store.last_error:
                self.presentation.save_notice = (
                    "Custom resume unavailable: " + candidate_store.last_error
                )
            _apply_presentation_profile(candidate_game, self.presentation)
            if (not self.custom_mode and game is not None
                    and _save_campaign_resume(self.resume_store, game, self.custom_mode)):
                self.resume_snapshot = snapshot_game(game)
                self.presentation.resume_available = True
            if game is not None:
                game.stop()
            self.game = candidate_game
            self.custom_resume_store = candidate_store
            self.custom_mode = True
            self.resume_save_elapsed = 0.0
            self.presentation.mode = "playing"
            self.presentation.custom_run_active = True
            self.presentation._last_deaths = candidate_game.deaths
            return candidate_game
        except (OSError, ValueError, TypeError, KeyError) as error:
            self.presentation.save_notice = "Could not start custom level: " + str(error)
            for entry in self.presentation.custom_level_entries:
                if entry.get("path") == requested_path:
                    entry["valid"] = False
                    entry["status"] = "Invalid"
                    entry["detail"] = str(error)
                    break
            return None

    def leave_custom_run(self, game: Game | None) -> None:
        """Persist the custom checkpoint and release its isolated runtime."""
        if game is not None and not game.level_complete:
            _save_custom_resume(self.custom_resume_store, game)
        self.custom_mode = False
        self.custom_resume_store = None
        self.resume_save_elapsed = 0.0
        self.presentation.custom_run_active = False
        if game is not None:
            game.stop()
        self.game = None
        self.presentation.set_custom_level_entries(
            scan_custom_levels(self.custom_levels_directory)
        )


    def update(self, game: Game | None, clock, audio, save_store) -> float:
        """Advance audio, simulation and persistence once for the current frame."""
        if game is not self.audio_game:
            if game is None:
                audio.stop_music()
            else:
                audio.start_stage(game)
            self.audio_game = game
        audio.set_music_enabled(self.presentation.options["music_enabled"])
        audio.set_sound_enabled(self.presentation.options["sound_enabled"])
        audio.set_paused(self.presentation.mode not in ("playing", "victory"))
        dt = min(clock.tick(TARGET_FPS) / 1000.0, MAX_FRAME_DELTA_SECONDS)
        if game is not None and self.presentation.mode == "playing":
            game.update(dt)
        if game is not None and self.presentation.mode in ("playing", "victory"):
            audio.update(dt, game)
        self.update_frame(game, dt, save_store)
        return dt

    def draw(self, screen, game: Game | None, renderer, narrator) -> None:
        """Render the active scene and maintain change-driven screen-reader output."""
        if game is not None and self.presentation.mode not in MENU_MODES:
            renderer.draw(screen, game)
        else:
            screen.fill((5, 37, 67))
        self.presentation.draw(screen, game)
        narrator.set_enabled(self.presentation.options["screen_reader"])
        if self.presentation.options["screen_reader"] and not narrator.available and not self.narrator_failure_reported:
            self.presentation.save_notice = (
                "Browser speech is unavailable in this browser."
                if is_browser()
                else "Screen-reader output unavailable. Install the optional accessibility extra."
            )
            self.narrator_failure_reported = True
        if self.presentation.options["screen_reader"] and narrator.available:
            signature = _narration_signature(self.presentation, game)
            if signature != self.last_narration_signature:
                announcement = self.presentation.narration_text(game)
                if announcement != self.last_announcement:
                    narrator.speak(announcement)
                    self.last_announcement = announcement
                self.last_narration_signature = signature
        elif not self.presentation.options["screen_reader"]:
            self.last_announcement = ""
            self.last_narration_signature = None


    def request_import_confirmation(self, source: str) -> None:
        self.pending_import_source = source
        self.presentation.mode = "import_confirm"
        self.presentation.save_notice = ""

    def receive_browser_upload(self, event) -> None:
        if not self.browser_import_pending:
            return
        self.browser_import_pending = False
        mime = str(getattr(event, "mimetype", ""))
        source = getattr(event, "text", None)
        if not isinstance(source, str):
            self.presentation.save_notice = "Import failed: browser did not provide UTF-8 text."
            return
        if mime and mime not in ("application/json", "text/json", "text/plain"):
            self.presentation.save_notice = "Import failed: choose a JSON save file."
            return
        self.request_import_confirmation(source)

    def handle_event(
        self, event, game: Game | None, resume_snapshot, save_store,
        *, development_shortcuts: bool = False,
    ):
        """Route one mapped SDL event and return the resulting runtime state."""
        if self.presentation.mode == "import_confirm" and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_n):
                self.pending_import_source = None
                self.presentation.mode = "title"
                self.presentation.save_notice = "Save import cancelled."
            elif event.key in (pygame.K_RETURN, pygame.K_y, pygame.K_SPACE):
                source = self.pending_import_source
                self.pending_import_source = None
                self.presentation.mode = "title"
                if source is not None:
                    game, resume_snapshot = self.apply_import(source, game, resume_snapshot, save_store)
            self.game, self.resume_snapshot = game, resume_snapshot
            return game, resume_snapshot

        if event.type == pygame.KEYDOWN and event.mod & pygame.KMOD_CTRL:
            if event.key == pygame.K_e:
                if self.custom_mode:
                    self.presentation.save_notice = "Custom runs cannot be exported as campaign resume saves."
                else:
                    self.export_save(game, resume_snapshot)
                return game, resume_snapshot
            if event.key == pygame.K_i:
                if self.custom_mode:
                    self.presentation.save_notice = "Save import is disabled during a custom run."
                elif self.file_picker.get("is_browser", is_browser)():
                    try:
                        self.browser_import_pending = True
                        self.file_picker.get("open_import_picker", open_import_picker)()
                    except Exception as error:
                        self.browser_import_pending = False
                        self.presentation.save_notice = "Import picker unavailable: " + str(error)
                else:
                    try:
                        imported_text = self.file_picker.get("pick_desktop_import_text", pick_desktop_import_text)()
                        if imported_text is not None:
                            self.request_import_confirmation(imported_text)
                    except Exception as error:
                        self.presentation.save_notice = "Import failed: " + str(error)
                return game, resume_snapshot

        if (event.type == pygame.KEYDOWN and event.key == pygame.K_r
                and self.presentation.mode == "title" and resume_snapshot is not None):
            try:
                game = _restore_campaign_resume(resume_snapshot, self.presentation)
                resume_snapshot = None
                self.presentation.resume_available = False
            except (ValueError, TypeError, KeyError) as error:
                self.presentation.save_notice = "Resume failed: " + str(error)
            self.game, self.resume_snapshot = game, resume_snapshot
            return game, resume_snapshot

        if event.type == pygame.KEYDOWN and self.presentation.mode == "playing" and game is not None:
            debug_target = _development_shortcut_target(
                event, custom_mode=self.custom_mode, enabled=development_shortcuts,
            )
            if debug_target is not None:
                shortcut_kind, stage = debug_target
                if shortcut_kind == "campaign":
                    self.presentation.request_campaign_level(stage)
                else:
                    game = self.presentation.begin(bonus=stage)
                resume_snapshot = None
                self.presentation.resume_available = False
                self.game, self.resume_snapshot = game, resume_snapshot
                return game, resume_snapshot
            character = solo_character_shortcut(event, game)
            if character is not None:
                game.select_character(character)
                return game, resume_snapshot

        previous_mode = self.presentation.mode
        replacement = self.presentation.handle_event(event, game)
        if replacement is not None:
            game = replacement
            resume_snapshot = None
            self.presentation.resume_available = False
        if self.presentation.mode == "custom_levels" and previous_mode != "custom_levels":
            self.presentation.set_custom_level_entries(scan_custom_levels(self.custom_levels_directory))
        if self.presentation.pending_custom_level_path is not None:
            requested_path = self.presentation.pending_custom_level_path
            self.presentation.pending_custom_level_path = None
            candidate = self.start_custom_run(requested_path, game, resume_snapshot)
            if candidate is not None:
                game = candidate
                resume_snapshot = self.resume_snapshot
        if self.custom_mode and self.presentation.mode == "custom_levels":
            self.leave_custom_run(game)
            game = self.game
        if game is not None:
            _configure_game_bindings(game, self.presentation.control_bindings)
        if _routes_gameplay_keydown(event, previous_mode, self.presentation.mode, game):
            key_name = pygame.key.name(event.key)
            if not game.handle_shade_key(key_name):
                if game.partner is not None and game.partner_input.accepts_key(key_name):
                    game.partner_input.press_key(key_name)
                elif game.input.accepts_key(key_name):
                    game.input.press_key(key_name)
        elif event.type == pygame.KEYUP and game is not None:
            key_name = pygame.key.name(event.key)
            game.input.release_key(key_name)
            game.partner_input.release_key(key_name)
        elif event.type == pygame.WINDOWFOCUSLOST and game is not None:
            game.input.release_all()
            game.partner_input.release_all()
        if game is not None:
            game.accessibility = {**self.presentation.options, "palette": self.presentation.palette}
            game.profile_name = self.presentation.profile_name
            game.profile_title = self.presentation.profile_title
        self.game, self.resume_snapshot = game, resume_snapshot
        return game, resume_snapshot


async def main(level_path: str | None = None) -> None:
    pygame.init()
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    except pygame.error:
        pass
    pygame.display.set_caption("Orca Adventure")
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    # Everything draws to a fixed logical canvas that is letterboxed into the window.
    screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    custom_mode = level_path is not None
    development_shortcuts = _development_shortcuts_enabled()
    game: Game | None = None
    if custom_mode:
        try:
            game = create_custom_level_game(level_path)
        except (OSError, LevelFileError, ValueError, TypeError, KeyError) as error:
            pygame.quit()
            raise SystemExit(f"Could not start custom level: {error}") from error
    renderer = Renderer()
    presentation = Presentation()
    custom_levels_directory = Path(__file__).resolve().parents[1] / "custom_levels"
    presentation.set_custom_level_entries(scan_custom_levels(custom_levels_directory))
    if custom_mode:
        presentation.mode = "playing"
        presentation.custom_run_active = True
        presentation.save_notice = "Custom level · campaign progress is disabled"
        _apply_presentation_profile(game, presentation)
    audio = AudioManager(
        music_enabled=presentation.options["music_enabled"],
        sound_enabled=presentation.options["sound_enabled"],
        seasonal_theme_enabled=is_christmas_music_date(),
    )
    save_store = SaveDataStore()
    resume_store = ResumeDataStore()
    custom_resume_store = (
        CustomResumeDataStore(game.custom_resume_path, game.custom_resume_id)
        if custom_mode and game is not None else None
    )
    if custom_resume_store is not None:
        custom_snapshot = custom_resume_store.load()
        if custom_snapshot is not None:
            try:
                restore_custom_game(game, custom_snapshot, game.custom_resume_id)
                presentation.save_notice = "Custom level progress restored."
            except (ValueError, TypeError, KeyError) as error:
                presentation.save_notice = "Custom resume unavailable: " + str(error)
        elif custom_resume_store.last_error:
            presentation.save_notice = "Custom resume unavailable: " + custom_resume_store.last_error
    resume_snapshot = None if custom_mode else resume_store.load()
    if resume_store.last_error:
        presentation.save_notice = "Resume unavailable: " + resume_store.last_error
    presentation.resume_available = resume_snapshot is not None
    controller = AppController(presentation, resume_store, custom_levels_directory)
    controller.game = game
    controller.custom_mode = custom_mode
    controller.custom_resume_store = custom_resume_store
    controller.resume_snapshot = resume_snapshot
    presentation.restore_progress(save_store.load())
    narrator = Narrator(presentation.options["screen_reader"])
    controller.narrator_failure_reported = bool(
        presentation.options["screen_reader"] and not narrator.available
    )
    if controller.narrator_failure_reported:
        presentation.save_notice = (
            "Browser speech is unavailable in this browser."
            if is_browser()
            else "Screen-reader output unavailable. Install the optional accessibility extra."
        )
    if save_store.last_error:
        presentation.save_notice = "Save not loaded: " + save_store.last_error

    if is_browser():
        try:
            add_browser_upload_listener(controller.receive_browser_upload)
        except Exception as error:
            presentation.save_notice = "Browser file import unavailable: " + str(error)

    while presentation.mode != "quit":
        window = pygame.display.get_surface() or window
        for event in pygame.event.get():
            event = map_event(event, window.get_size(), (WINDOW_WIDTH, WINDOW_HEIGHT))
            if event.type == pygame.QUIT:
                presentation.mode = "quit"
                if game is not None:
                    game.stop()
                continue
            game, resume_snapshot = controller.handle_event(
                event, game, resume_snapshot, save_store,
                development_shortcuts=development_shortcuts,
            )
            custom_mode = controller.custom_mode
            custom_resume_store = controller.custom_resume_store

        _save_campaign_progress(save_store, presentation, custom_mode)
        if not custom_mode and save_store.last_error:
            presentation.save_notice = "Save warning: " + save_store.last_error

        controller.update(game, clock, audio, save_store)
        resume_snapshot = controller.resume_snapshot
        controller.draw(screen, game, renderer, narrator)
        present(window, screen)
        pygame.display.flip()
        await asyncio.sleep(0)

    if custom_mode:
        if game is not None and not game.level_complete:
            _save_custom_resume(custom_resume_store, game)
    else:
        _save_campaign_resume(resume_store, game, custom_mode)
        _save_campaign_progress(save_store, presentation, custom_mode)
    narrator.close()
    audio.dispose()
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main(level_path=parse_level_argument(sys.argv[1:])))
