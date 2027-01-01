"""Palette filtering, tool cycling and cached palette artwork.

Requirements: OG-EDITOR-REQ-003, OG-EDITOR-REQ-011.
"""
from __future__ import annotations

from .shared import *  # noqa: F401,F403


class EditorPaletteMixin:
    def palette_icon(self, tool: str) -> pygame.Surface:
        if tool not in self.icon_cache:
            preview = None
            try:
                if tool in ENEMY_TYPES: preview = self.enemy_sprite_loader.preview(tool, 40)
                elif tool.startswith("boss:"): preview = self.boss_sprite_loader.preview(tool.split(":", 1)[1], 40)
            except (OSError, pygame.error, RuntimeError):
                preview = None
            self.icon_cache[tool] = preview if preview is not None else make_icon(tool, round(40*self.ui_scale))
        icon = self.icon_cache[tool]
        if icon.get_width() != round(40*self.ui_scale):
            icon = pygame.transform.smoothscale(icon, (round(40*self.ui_scale), round(40*self.ui_scale)))
        return icon

    def filtered_palette(self) -> list[tuple[str, str]]:
        query = self.palette_search.casefold().strip()
        if query:
            # Search is global rather than constrained to the currently
            # selected category; a search for an enemy or editor mechanic
            # must be able to discover tools outside the active tab.
            entries = [
                entry for entry in PALETTE
                if query in entry[0].casefold() or query in entry[1].casefold()
            ]
            unique_entries: list[tuple[str, str]] = []
            seen: set[str] = set()
            for entry in entries:
                if entry[1] in seen:
                    continue
                seen.add(entry[1])
                unique_entries.append(entry)
            return unique_entries

        groups = [
            {"select", "pan", "erase"}, {"platform", "one_way", "slope"},
            {"spikes", "vent"}, set(ENEMY_TYPES),
            {"sea-berry", "golden-krill", "bubble-shell", "double-shot", "life", "checkpoint", "badge", "pearl"},
            set(), {"start", "exit"}, set(),
        ]
        group = groups[self.palette_group]
        if self.palette_group == 5:
            entries = [entry for entry in PALETTE if entry[1].startswith("decoration:")]
        elif self.palette_group == 7:
            mechanics = {"puzzle_device", "magnetic_field", "movable_object", "movable_stop", "moving_platform", "current_zone", "echo_surface", "ecosystem_field", "kelp_field", "gravity_field", "predator_actor", "prey_actor", "predator_prey_refuge", "predator_prey_occluder", "surface_profile", "surface_opening", "light_source", "light_mirror", "light_receiver", "light_prism", "light_obstacle", "boss_station", "acoustic_chamber", "acoustic_console", "shade_plate", "companion_start", "companion_task", "school_start", "school_waypoint", "school_lure", "school_plate", "school_entity_current", "diver_plate", "duet_role_plate", "breath_zone", "air_pocket", "pressure_zone", "pressure_dome", "pressure_field", "pressure_emitter", "pressure_relay", "tide_pool", "campaign_sequence", "campaign_fan", "campaign_deflector", "campaign_frost_zone", "campaign_phased_current", "campaign_pressure_pulse", "campaign_thermal_field", "campaign_root_weight", "campaign_anchor"}
            entries = [entry for entry in PALETTE if entry[1].startswith("boss:") or entry[1] in mechanics]
        else:
            entries = [entry for entry in PALETTE if entry[1] in group]
        return entries

    def _cycle_palette_tool(self, direction: int) -> bool:
        """Select the previous/next item in the active palette group."""
        entries = self.filtered_palette()
        if not entries:
            self.palette_focus_tool = None
            return False
        tools = [tool for _, tool in entries]
        current = self.tool if self.tool in tools else self.palette_focus_tool
        index = tools.index(current) if current in tools else (-1 if direction > 0 else 0)
        index = (index + (1 if direction > 0 else -1)) % len(tools)
        self.tool = tools[index]
        self.palette_focus_tool = self.tool
        row_height = 27
        visible_rows = max(1, (self.screen.get_height() - STATUS - 110) // row_height)
        start, _ = visible_window(len(tools), index, visible_rows)
        current_start = self.palette_scroll // row_height
        if not current_start <= index < current_start + visible_rows:
            self.palette_scroll = start * row_height
        return True
