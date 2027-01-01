"""Pygame canvas and editor error-screen rendering.

Requirements: OG-EDITOR-REQ-008, OG-EDITOR-REQ-011.
"""
from __future__ import annotations

# Shared editor state remains on Editor; these mixins isolate cohesive workflows.
from .shared import *  # noqa: F401,F403


class EditorRenderingMixin:
    def _draw_document_error_screen(self, errors: list) -> None:
        """Show validation feedback without rendering malformed document values."""
        self.screen.fill((24, 30, 42))
        title = self.font.render("This level needs repair before it can be edited", True, (255, 190, 130))
        self.screen.blit(title, (28, 28))
        self.screen.blit(
            self.small.render("Open another file with Ctrl+O, or close the editor.", True, (205, 218, 230)),
            (28, 58),
        )
        for index, issue in enumerate(errors[:24]):
            line = self.small.render(f"• {issue.message}"[:145], True, (235, 220, 205))
            self.screen.blit(line, (32, 92 + index * 21))
        if len(errors) > 24:
            extra = self.small.render(f"…and {len(errors) - 24} more validation errors", True, (205, 218, 230))
            self.screen.blit(extra, (32, 92 + 24 * 21))
        pygame.display.flip()

    def draw(self) -> None:
        errors = self._document_errors()
        if errors:
            self._draw_document_error_screen(errors)
            return
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
        for name, x in menu_positions.items():
            active = self.menu_open == name
            if active: pygame.draw.rect(self.screen, (54, 105, 130), (x-5, 7, 54, 28), border_radius=4)
            self.screen.blit(self.font.render(name, True, (235, 242, 247)), (x, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR - 16, 25)
        pygame.draw.rect(self.screen, (10, 18, 29), search_rect, border_radius=4)
        pygame.draw.rect(
            self.screen, (255, 218, 92) if self.palette_search_focus else (76, 105, 126),
            search_rect, 2 if self.palette_search_focus else 1, border_radius=4,
        )
        search_label = self.palette_search or ("Type to filter…" if self.palette_search_focus else "Search palette…")
        search_surface = self.small.render(search_label[:24], True, (245, 248, 250))
        self.screen.blit(search_surface, (14, 54))
        if self.palette_search_focus:
            caret_x = min(search_rect.right - 5, 16 + search_surface.get_width())
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, 53), (caret_x, 68), 2)
        group_names = ("Select", "Terrain", "Hazards", "Enemies", "Items", "Decor", "Markers", "Boss")
        self.screen.blit(self.small.render(f"{self.palette_group + 1}/8 {group_names[self.palette_group]} · 1–8 groups", True, (160, 205, 220)), (10, 78))
        self.screen.set_clip(pygame.Rect(0, 100, SIDEBAR, sh - STATUS - 100))
        palette_entries = self.filtered_palette()
        for i, (label, tool) in enumerate(palette_entries):
            y = 104 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if tool == self.palette_focus_tool:
                pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.palette_icon(tool)
            self.screen.blit(pygame.transform.smoothscale(icon, (round(22*self.ui_scale), round(22*self.ui_scale))), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        if self.hovered_tool and pygame.time.get_ticks()-self.hover_started >= 500:
            label = next((name for name, tool in PALETTE if tool == self.hovered_tool), self.hovered_tool)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            tip = self.small.render(f"{label} · {self.hovered_tool}", True, (245, 248, 250))
            tip_rect = tip.get_rect(topleft=(min(sw-220, mouse_x+12), min(sh-40, mouse_y+12)))
            pygame.draw.rect(self.screen, (12, 22, 36), tip_rect.inflate(12, 8), border_radius=4)
            self.screen.blit(tip, tip_rect)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
        self._draw_layer_panel(sw, sh)
        issues = validate_level(self.doc)
        errors = sum(i.severity == "error" for i in issues)
        warnings = sum(i.severity == "warning" for i in issues)
        status = f"{self.message}    Zoom {self.zoom:.1f}×    Grid {self.grid}    Errors {errors} / Warnings {warnings}"
        pygame.draw.rect(self.screen, (10, 17, 28), (0, sh - STATUS, sw, STATUS))
        self.screen.blit(self.small.render(status[:180], True, (215, 225, 233)), (10, sh - STATUS + 7))
        if self.dialog:
            self._draw_dialog(sw, sh)
        if self.help_open:
            self._draw_help(sw, sh)
        if self.context_open:
            actions = self._context_actions()
            x, y = self.context_pos
            context_height = len(actions) * 25 + 8
            rect = pygame.Rect(min(sw-170, x), min(sh-context_height-6, y), 160, context_height)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(actions):
                row_y = rect.y+4+index*25
                if index == self.context_index:
                    focus_rect = pygame.Rect(rect.x+4, row_y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, row_y+5))
        if self.menu_open:
            items = self._menu_definitions()[self.menu_open]
            menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
            rect = pygame.Rect(menu_positions[self.menu_open]-5, 42, 190, len(items)*25+8)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(items):
                y = rect.y+4+index*25
                if index == self.menu_index:
                    focus_rect = pygame.Rect(rect.x+4, y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, y+5))
        pygame.display.flip()

    def _draw_profile_authoring(self, screen_rect) -> None:
        def number(value, default: float = 0.0) -> float:
            if isinstance(value, bool):
                return default
            try:
                result = float(value)
            except (TypeError, ValueError, OverflowError):
                return default
            return result if math.isfinite(result) else default

        def selected(key: str, index: int = 0) -> bool:
            return self.selected == (key, index) or (key, index) in self.selected_items

        def draw_rect(key: str, index: int, item: dict, colour: tuple[int, int, int], label: str) -> None:
            rect = screen_rect(number(item.get("x", 0)), number(item.get("y", 0)),
                               number(item.get("w", 1)), number(item.get("h", 1)))
            pygame.draw.rect(self.screen, colour, rect, 2, border_radius=4)
            if selected(key, index):
                pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(6, 6), 2, border_radius=5)
            if self.show_overlays:
                self.screen.blit(self.small.render(label[:22], True, colour),
                                 (rect.left + 3, max(42, rect.top - 17)))

        objective = self.doc.get("objective", {})
        memory = objective.get("acoustic_memory", {}) if isinstance(objective, dict) else {}
        bounds = memory.get("bounds") if isinstance(memory, dict) else None
        if isinstance(bounds, dict):
            draw_rect("acoustic_chamber", 0, bounds, (150, 210, 255), "Acoustic chamber")
        console = memory.get("console") if isinstance(memory, dict) else None
        if isinstance(console, dict):
            centre = screen_rect(number(console.get("x", 0)) - 1, number(console.get("y", 0)) - 1, 2, 2).center
            radius = max(5, round(number(console.get("radius", 32)) * self.zoom))
            pygame.draw.circle(self.screen, (255, 220, 125), centre, radius, 2)
            pygame.draw.circle(self.screen, (255, 245, 205), centre, max(3, round(5 * self.zoom)), 2)
            if selected("acoustic_console"):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, radius + 5, 2)
            if self.show_overlays:
                self.screen.blit(self.small.render("Acoustic console", True, (255, 230, 160)),
                                 (centre[0] + radius + 3, centre[1] - 8))

        shade = objective.get("shade", {}) if isinstance(objective, dict) else {}
        for index, plate in enumerate(shade.get("plates", []) if isinstance(shade, dict) else []):
            if isinstance(plate, dict):
                draw_rect("shade_plates", index, plate, (198, 155, 255),
                          f"Shade plate · {plate.get('device_id', '')}")

        companion = objective.get("companion", {}) if isinstance(objective, dict) else {}
        if isinstance(companion, dict):
            start = companion.get("start")
            task = companion.get("task")
            anchors = (
                ("companion_start", start, (126, 238, 195), "Companion start"),
                ("companion_task", task, (255, 191, 116), "Companion task"),
            )
            points = {}
            for key, item, colour, label in anchors:
                if not isinstance(item, dict) or "x" not in item or "y" not in item:
                    continue
                point = screen_rect(number(item["x"]) - 1, number(item["y"]) - 1, 2, 2).center
                points[key] = point
                radius = max(8, round(10 * self.zoom))
                if key == "companion_start":
                    pygame.draw.ellipse(self.screen, colour,
                                        pygame.Rect(point[0] - radius, point[1] - radius // 2,
                                                    radius * 2, radius))
                    pygame.draw.polygon(self.screen, colour, [
                        (point[0] + radius, point[1]),
                        (point[0] + radius + 7, point[1] - 5),
                        (point[0] + radius + 7, point[1] + 5),
                    ])
                else:
                    pygame.draw.polygon(self.screen, colour, [
                        (point[0], point[1] - radius), (point[0] + radius, point[1]),
                        (point[0], point[1] + radius), (point[0] - radius, point[1]),
                    ], 2)
                if selected(key):
                    pygame.draw.circle(self.screen, (255, 255, 255), point, radius + 6, 2)
                if self.show_overlays:
                    suffix = str(item.get("device_id", "")) if key == "companion_task" else ""
                    self.screen.blit(self.small.render(f"{label} {suffix}"[:26], True, colour),
                                     (point[0] + radius + 4, point[1] - 8))
            if "companion_start" in points and "companion_task" in points:
                pygame.draw.line(self.screen, (150, 190, 185),
                                 points["companion_start"], points["companion_task"], 1)
            for index, plate in enumerate(companion.get("plates", [])):
                if isinstance(plate, dict):
                    draw_rect("companion_plates", index, plate, (126, 218, 190),
                              f"Companion plate · {plate.get('device_id', '')}")

        school = objective.get("school", {}) if isinstance(objective, dict) else {}
        if isinstance(school, dict) and school:
            start = school.get("start", {})
            start_point = None
            if isinstance(start, dict) and {"x", "y"}.issubset(start):
                start_point = screen_rect(number(start["x"]) - 1, number(start["y"]) - 1, 2, 2).center
                radius = max(8, round(12 * self.zoom))
                pygame.draw.ellipse(self.screen, (114, 226, 190),
                                    pygame.Rect(start_point[0] - radius, start_point[1] - radius // 2,
                                                radius * 2, radius))
                if selected("school_start"):
                    pygame.draw.circle(self.screen, (255, 255, 255), start_point, radius + 6, 2)
                call_radius = max(6, round(min(number(school.get("call_radius", 900.0)), 1400.0) * self.zoom))
                pygame.draw.circle(self.screen, (95, 194, 169), start_point, call_radius, 1)
                offsets = school.get("member_offsets", (-18.0, -9.0, 0.0, 9.0, 18.0))
                member_count = max(1, min(12, int(school.get("member_count", len(offsets) or 5))))
                for member_index in range(member_count):
                    offset = number(offsets[member_index % len(offsets)]) if isinstance(offsets, (list, tuple)) and offsets else (member_index - (member_count - 1) / 2.0) * 9.0
                    dot = screen_rect(number(start.get("x", 0.0)) + offset - 3.0,
                                      number(start.get("y", 0.0)) - 3.0, 6.0, 6.0).center
                    pygame.draw.circle(self.screen, (216, 249, 235), dot, max(2, round(3 * self.zoom)))
                if self.show_overlays:
                    self.screen.blit(self.small.render("School start / call radius", True, (135, 245, 205)),
                                     (start_point[0] + radius + 4, start_point[1] - 8))
            bounds = school.get("bounds")
            if isinstance(bounds, (list, tuple)) and len(bounds) == 4:
                min_x, min_y, max_x, max_y = (number(value) for value in bounds)
                rect = screen_rect(min_x, min_y, max_x - min_x, max_y - min_y)
                pygame.draw.rect(self.screen, (110, 178, 160), rect, 1, border_radius=5)
                if self.show_overlays:
                    self.screen.blit(self.small.render("School bounds", True, (110, 205, 176)),
                                     (rect.left + 3, max(42, rect.top - 16)))
            route = school.get("route", [])
            route_points = []
            for index, waypoint in enumerate(route if isinstance(route, list) else []):
                if not isinstance(waypoint, dict):
                    continue
                point = screen_rect(number(waypoint.get("x")) - 1,
                                    number(waypoint.get("y")) - 1, 2, 2).center
                route_points.append(point)
                pygame.draw.circle(self.screen, (255, 214, 116), point,
                                   max(5, round(7 * self.zoom)), 2)
                if selected("school_route", index):
                    pygame.draw.circle(self.screen, (255, 255, 255), point,
                                       max(10, round(13 * self.zoom)), 2)
                if self.show_overlays:
                    label = f"{index + 1}: {waypoint.get('device_id', 'unlocked')}"
                    self.screen.blit(self.small.render(label[:24], True, (255, 220, 144)),
                                     (point[0] + 8, point[1] - 8))
            if len(route_points) > 1:
                pygame.draw.lines(self.screen, (220, 183, 103), False, route_points, 2)
            lure = school.get("lure")
            if isinstance(lure, dict) and {"x", "y"}.issubset(lure):
                point = screen_rect(number(lure["x"]) - 1, number(lure["y"]) - 1, 2, 2).center
                radius = max(6, round(number(lure.get("radius", 60.0)) * self.zoom))
                pygame.draw.circle(self.screen, (180, 236, 255), point, radius, 1)
                pygame.draw.circle(self.screen, (180, 236, 255), point, max(5, round(7 * self.zoom)), 2)
                if selected("school_lure"):
                    pygame.draw.circle(self.screen, (255, 255, 255), point, radius + 5, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render("School lure", True, (180, 236, 255)),
                                     (point[0] + radius + 3, point[1] - 8))
            plate = school.get("plate")
            if isinstance(plate, dict) and {"x", "y"}.issubset(plate):
                point = screen_rect(number(plate["x"]) - 1, number(plate["y"]) - 1, 2, 2).center
                radius = max(6, round(number(plate.get("radius", 58.0)) * self.zoom))
                pygame.draw.circle(self.screen, (246, 190, 126), point, radius, 2)
                if selected("school_plate"):
                    pygame.draw.circle(self.screen, (255, 255, 255), point, radius + 5, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render("School plate", True, (255, 208, 153)),
                                     (point[0] + radius + 3, point[1] - 8))
            entity_current = school.get("entity_current")
            if isinstance(entity_current, dict) and all(key in entity_current for key in ("x", "y", "w", "h")):
                draw_rect("school_entity_current", 0, entity_current, (98, 182, 232),
                          "School entity current")
                centre = screen_rect(
                    number(entity_current["x"]) + number(entity_current["w"]) / 2 - 1,
                    number(entity_current["y"]) + number(entity_current["h"]) / 2 - 1, 2, 2,
                ).center
                vx, vy = number(entity_current.get("flow_x")), number(entity_current.get("flow_y"))
                magnitude = math.hypot(vx, vy)
                if magnitude > 1e-8:
                    length = max(12, round(32 * self.zoom))
                    end = (round(centre[0] + vx / magnitude * length),
                           round(centre[1] + vy / magnitude * length))
                    pygame.draw.line(self.screen, (135, 205, 250), centre, end, 2)
                    pygame.draw.circle(self.screen, (135, 205, 250), end, 3)

        duet = objective.get("duet", {}) if isinstance(objective, dict) else {}
        if isinstance(duet, dict):
            cache_marker = duet.get("cache_marker")
            if isinstance(cache_marker, dict) and {"x", "y"}.issubset(cache_marker):
                point = screen_rect(number(cache_marker["x"]) - 1,
                                    number(cache_marker["y"]) - 1, 2, 2).center
                radius = max(7, round(11 * self.zoom))
                pygame.draw.rect(self.screen, (235, 190, 126),
                                 pygame.Rect(point[0] - radius, point[1] - radius,
                                             radius * 2, radius * 2), 2, border_radius=3)
                if selected("duet_cache"):
                    pygame.draw.rect(self.screen, (255, 255, 255),
                                     pygame.Rect(point[0] - radius - 5, point[1] - radius - 5,
                                                 radius * 2 + 10, radius * 2 + 10), 2, border_radius=4)
                if self.show_overlays:
                    self.screen.blit(self.small.render("Duet cache", True, (255, 215, 160)),
                                     (point[0] + radius + 3, point[1] - 8))
        objective_plates = objective.get("diver_plates", []) if isinstance(objective, dict) else []
        for index, plate in enumerate(objective_plates if isinstance(objective_plates, list) else []):
            if isinstance(plate, dict):
                role = str(plate.get("role", f"Player {int(plate.get('actor_index', -1)) + 1}" if type(plate.get("actor_index")) is int else "Diver plate"))
                draw_rect("diver_plates", index, plate, (198, 155, 255),
                          f"{role} · {plate.get('device_id', '')}")

        breath = self.doc.get("breath_profile", {})
        if isinstance(breath, dict):
            zone = breath.get("zone")
            if isinstance(zone, list) and len(zone) == 4:
                rect = screen_rect(*[number(value) for value in zone])
                pygame.draw.rect(self.screen, (80, 205, 235), rect, 2, border_radius=4)
                if selected("breath_zone"):
                    pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(6, 6), 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render("Breath zone", True, (120, 225, 245)),
                                     (rect.left + 3, max(42, rect.top - 17)))
            for index, pocket in enumerate(breath.get("pockets", [])):
                if isinstance(pocket, dict):
                    draw_rect("breath_pockets", index, pocket, (106, 235, 220), "Air refill pocket")

        pressure = self.doc.get("pressure_profile", {})
        if isinstance(pressure, dict):
            zone = pressure.get("zone")
            if isinstance(zone, list) and len(zone) == 4:
                rect = screen_rect(*[number(value) for value in zone])
                pygame.draw.rect(self.screen, (183, 142, 245), rect, 2, border_radius=4)
                if selected("pressure_zone"):
                    pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(6, 6), 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render("Pressure zone", True, (205, 175, 255)),
                                     (rect.left + 3, max(42, rect.top - 17)))
            for index, pool in enumerate(pressure.get("water_volumes", [])):
                if not isinstance(pool, dict):
                    continue
                draw_rect(
                    "water_volumes", index, pool, (73, 196, 211),
                    f"Tide pool · sluice {pool.get('device_id') or 'open'} · bell {pool.get('hold_device_id') or 'none'}",
                )
                x, y = number(pool.get("x", 0)), number(pool.get("y", 0))
                width = number(pool.get("w", 1))
                surface_y = number(pool.get("surface_y", y + number(pool.get("h", 1))))
                waterline = screen_rect(x, surface_y, width, 2)
                pygame.draw.line(self.screen, (112, 240, 230),
                                 waterline.topleft, waterline.topright, 3)
                if self.show_overlays:
                    self.screen.blit(
                        self.small.render("TIDE", True, (135, 245, 232)),
                        (waterline.left + 4, max(42, waterline.top - 17)),
                    )
            for index, dome in enumerate(pressure.get("domes", [])):
                if isinstance(dome, dict):
                    draw_rect("pressure_domes", index, dome, (124, 190, 255),
                              f"Safety dome · {dome.get('device_id') or 'ungated'}")
            for index, field in enumerate(pressure.get("fields", [])):
                if not isinstance(field, dict):
                    continue
                draw_rect("pressure_fields", index, field, (100, 160, 250),
                          f"Pressure field · {field.get('id', '')}")
                centre = screen_rect(
                    number(field.get("x", 0)) + number(field.get("w", 1)) / 2 - 1,
                    number(field.get("y", 0)) + number(field.get("h", 1)) / 2 - 1, 2, 2,
                ).center
                vx, vy = number(field.get("vx", 0)), number(field.get("vy", 0))
                magnitude = math.hypot(vx, vy)
                if magnitude > 1e-8:
                    length = max(10, round(28 * self.zoom))
                    end = (round(centre[0] + vx / magnitude * length),
                           round(centre[1] + vy / magnitude * length))
                    pygame.draw.line(self.screen, (165, 205, 255), centre, end, 2)
                    pygame.draw.circle(self.screen, (165, 205, 255), end, 3)
            for key, section, colour, label in (
                ("pressure_emitters", "emitters", (255, 195, 110), "Pressure emitter"),
                ("pressure_relays", "relays", (255, 140, 180), "Pressure relay"),
            ):
                for index, item in enumerate(pressure.get(section, [])):
                    if not isinstance(item, dict):
                        continue
                    centre = screen_rect(number(item.get("x", 0)) - 1,
                                         number(item.get("y", 0)) - 1, 2, 2).center
                    radius = max(7, round(9 * self.zoom))
                    pygame.draw.circle(self.screen, colour, centre, radius, 2)
                    if selected(key, index):
                        pygame.draw.circle(self.screen, (255, 255, 255), centre, radius + 5, 2)
                    direction = item.get("direction", [1, 0])
                    if isinstance(direction, (list, tuple)) and len(direction) == 2:
                        dx, dy = number(direction[0]), number(direction[1])
                        magnitude = math.hypot(dx, dy)
                        if magnitude > 1e-8:
                            end = (round(centre[0] + dx / magnitude * radius * 2),
                                   round(centre[1] + dy / magnitude * radius * 2))
                            pygame.draw.line(self.screen, colour, centre, end, 2)
                    if self.show_overlays:
                        self.screen.blit(self.small.render(label, True, colour),
                                         (centre[0] + radius + 3, centre[1] - 8))

        campaign_runtime = objective.get("campaign_runtime", {}) if isinstance(objective, dict) else {}
        if isinstance(campaign_runtime, dict) and campaign_runtime.get("schema_version") == 1:
            sequences = campaign_runtime.get("ordered_sequences", [])
            for index, sequence in enumerate(sequences if isinstance(sequences, list) else []):
                if isinstance(sequence, dict):
                    draw_rect("campaign_sequences", index, sequence, (235, 206, 132),
                              f"Sequence · {sequence.get('id', '')}")
            for key, section, colour, label in (
                ("campaign_frost_zones", "frost_zones", (122, 194, 255), "Frost zone"),
                ("campaign_phased_currents", "phased_currents", (92, 190, 235), "Phased current"),
                ("campaign_thermal_fields", "thermal_fields", (255, 158, 102), "Thermal field"),
                ("campaign_root_weights", "root_weights", (190, 148, 236), "Root weight"),
                ("campaign_anchors", "anchors", (214, 174, 255), "Root anchor"),
            ):
                items = campaign_runtime.get(section, [])
                for index, item in enumerate(items if isinstance(items, list) else []):
                    if isinstance(item, dict):
                        draw_rect(key, index, item, colour, f"{label} · {item.get('id', '')}")
                        if key in {"campaign_root_weights", "campaign_anchors"}:
                            start = (number(item.get("start_x", item.get("x", 0))) + number(item.get("w", 0)) / 2,
                                     number(item.get("start_y", item.get("y", 0))) + number(item.get("h", 0)) / 2)
                            target = (number(item.get("target_x", start[0])),
                                      number(item.get("target_y", start[1])))
                            start_screen = screen_rect(start[0] - 2, start[1] - 2, 4, 4).center
                            target_screen = screen_rect(target[0] - 5, target[1] - 5, 10, 10).center
                            pygame.draw.line(self.screen, colour, start_screen, target_screen, 2)
                            pygame.draw.circle(self.screen, colour, target_screen, max(4, round(5 * self.zoom)), 2)
                            plate = screen_rect(
                                number(item.get("plate_x", target[0] - 48)),
                                number(item.get("plate_y", target[1] - 24)),
                                number(item.get("plate_w", 96)),
                                number(item.get("plate_h", 48)),
                            )
                            pygame.draw.rect(self.screen, colour, plate, 1)
            for key, section, colour, label in (
                ("campaign_fans", "rotating_fans", (248, 216, 112), "Fan"),
                ("campaign_deflectors", "deflectors", (120, 224, 192), "Deflector"),
                ("campaign_pressure_pulses", "pressure_pulses", (255, 138, 128), "Pressure pulse"),
            ):
                items = campaign_runtime.get(section, [])
                for index, item in enumerate(items if isinstance(items, list) else []):
                    if not isinstance(item, dict):
                        continue
                    cx, cy = screen_rect(number(item.get("x", 0)) - 1,
                                         number(item.get("y", 0)) - 1, 2, 2).center
                    radius = max(7, round(number(item.get("radius", 28.0)) * self.zoom))
                    if key == "campaign_fans":
                        radius = max(10, round(number(item.get("range", 560.0)) * self.zoom))
                        device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                       if isinstance(entry, dict) and entry.get("id") == item.get("device_id")), {})
                        cycle = max(2, int(item.get("orientation_cycle", 4)))
                        state = device.get("initial_state", item.get("orientation", 0))
                        state = state if type(state) is int else int(item.get("orientation", 0))
                        angle = (state % cycle) * (2 * math.pi / cycle)
                        half_angle = max(0.01, min(math.pi, number(item.get("half_angle", 0.55))))
                        arc_rect = pygame.Rect(cx - radius, cy - radius, radius * 2, radius * 2)
                        pygame.draw.arc(self.screen, colour, arc_rect, angle - half_angle, angle + half_angle, 2)
                        for edge_angle in (angle - half_angle, angle + half_angle):
                            endpoint = (round(cx + math.cos(edge_angle) * radius),
                                        round(cy + math.sin(edge_angle) * radius))
                            pygame.draw.line(self.screen, colour, (cx, cy), endpoint, 2)
                        endpoint = (round(cx + math.cos(angle) * radius),
                                    round(cy + math.sin(angle) * radius))
                        pygame.draw.line(self.screen, colour, (cx, cy), endpoint, 3)
                    elif key == "campaign_deflectors":
                        device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                       if isinstance(entry, dict) and entry.get("id") == item.get("device_id")), {})
                        cycle = max(2, int(item.get("orientation_cycle", 4)))
                        state = device.get("initial_state", item.get("orientation", 0))
                        state = state if type(state) is int else int(item.get("orientation", 0))
                        angle = (state % cycle) * (2 * math.pi / cycle)
                        dx, dy = math.cos(angle) * radius, math.sin(angle) * radius
                        pygame.draw.circle(self.screen, colour, (cx, cy), radius, 1)
                        pygame.draw.line(self.screen, colour,
                                         (round(cx - dx), round(cy - dy)),
                                         (round(cx + dx), round(cy + dy)), 3)
                    else:
                        range_radius = max(12, round(number(item.get("range", 720.0)) * self.zoom))
                        half_angle = max(0.01, min(math.pi, number(item.get("half_angle", 0.42))))
                        arc_rect = pygame.Rect(cx - range_radius, cy - range_radius,
                                               range_radius * 2, range_radius * 2)
                        pygame.draw.arc(self.screen, colour, arc_rect, -half_angle, half_angle, 2)
                        for edge_angle in (-half_angle, half_angle):
                            endpoint = (round(cx + math.cos(edge_angle) * range_radius),
                                        round(cy + math.sin(edge_angle) * range_radius))
                            pygame.draw.line(self.screen, colour, (cx, cy), endpoint, 2)
                        pygame.draw.circle(self.screen, colour, (cx, cy), 5, 2)
                    if selected(key, index):
                        pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), radius + 6, 2)
                    if self.show_overlays:
                        self.screen.blit(self.small.render(
                            f"{label} · {item.get('id', '')}"[:25], True, colour),
                            (cx + radius + 3, cy - 8))

    def _canvas_scrollbar_geometry(self, canvas: pygame.Rect | None = None) -> dict[str, dict]:
        """Return visible scrollbar tracks, thumbs and world-space scroll limits."""
        if self.screen is None:
            return {}
        if canvas is None:
            sw, sh = self.screen.get_size()
            canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        zoom = max(0.01, float(self.zoom))
        world_width = max(1.0, float(self._required_doc_value("width")))
        world_height = max(1.0, float(self._required_doc_value("height")))
        visible_width = canvas.width / zoom
        visible_height = canvas.height / zoom
        max_x = max(0.0, world_width - visible_width)
        max_y = max(0.0, world_height - visible_height)
        thickness = 11
        inset = 3
        bars: dict[str, dict] = {}

        if max_x > 0.5:
            track = pygame.Rect(
                canvas.left + 4, canvas.bottom - thickness - inset,
                max(1, canvas.width - 8 - (thickness + inset if max_y > 0.5 else 0)),
                thickness,
            )
            thumb_length = min(
                track.width,
                max(28, round(track.width * min(1.0, visible_width / world_width))),
            )
            travel = max(0, track.width - thumb_length)
            offset = round(travel * max(0.0, min(max_x, float(self.camera_x))) / max_x)
            thumb = pygame.Rect(track.x + offset, track.y, thumb_length, track.height)
            bars["x"] = {"track": track, "thumb": thumb, "travel": travel, "max_scroll": max_x}

        if max_y > 0.5:
            track = pygame.Rect(
                canvas.right - thickness - inset, canvas.top + 4, thickness,
                max(1, canvas.height - 8 - (thickness + inset if max_x > 0.5 else 0)),
            )
            thumb_length = min(
                track.height,
                max(28, round(track.height * min(1.0, visible_height / world_height))),
            )
            travel = max(0, track.height - thumb_length)
            offset = round(travel * max(0.0, min(max_y, float(self.camera_y))) / max_y)
            thumb = pygame.Rect(track.x, track.y + offset, track.width, thumb_length)
            bars["y"] = {"track": track, "thumb": thumb, "travel": travel, "max_scroll": max_y}
        return bars

    def _set_canvas_scrollbar_from_pointer(self, axis: str, pointer: int, grab_offset: int) -> None:
        """Map a pointer position on a scrollbar thumb to its camera offset."""
        bar = self._canvas_scrollbar_geometry().get(axis)
        if bar is None:
            return
        track = bar["track"]
        thumb = bar["thumb"]
        track_start = track.x if axis == "x" else track.y
        thumb_length = thumb.width if axis == "x" else thumb.height
        travel = bar["travel"]
        if travel <= 0:
            setattr(self, "camera_x" if axis == "x" else "camera_y", 0.0)
            return
        thumb_start = max(0, min(travel, int(pointer - grab_offset - track_start)))
        setattr(
            self, "camera_x" if axis == "x" else "camera_y",
            bar["max_scroll"] * thumb_start / travel,
        )

    def _draw_canvas_scrollbars(self, canvas: pygame.Rect) -> None:
        """Draw compact, high-contrast scrollbars over the canvas edges."""
        bars = self._canvas_scrollbar_geometry(canvas)
        for bar in bars.values():
            track, thumb = bar["track"], bar["thumb"]
            pygame.draw.rect(self.screen, (9, 20, 31), track, border_radius=5)
            pygame.draw.rect(self.screen, (69, 111, 130), track, 1, border_radius=5)
            pygame.draw.rect(self.screen, (82, 166, 190), thumb, border_radius=5)
            pygame.draw.rect(self.screen, (219, 246, 248), thumb, 1, border_radius=5)

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self._required_doc_value("background")["top"])
        bottom = pygame.Color(self._required_doc_value("background")["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + (y-self.camera_y)*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            first_y = int(self.camera_y // step) * step
            for y in range(first_y, int(self.camera_y + canvas.height/self.zoom) + step, step):
                sy = round(canvas.top + (y-self.camera_y)*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self._required_doc_value("platforms")):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 0.001:
                cx, cy = rect.center
                half_w, half_h = rect.width/2, rect.height/2
                corners = [(-half_w,-half_h),(half_w,-half_h),(half_w,half_h),(-half_w,half_h)]
                points = [(round(cx+dx*math.cos(angle)-dy*math.sin(angle)),
                           round(cy+dx*math.sin(angle)+dy*math.cos(angle))) for dx,dy in corners]
                pygame.draw.polygon(self.screen, colour, points)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(p["id"], True, (245, 240, 200)), (rect.x+4, rect.y-15))
            if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc.get("hazards", [])):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc.get("enemies", [])):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            if e["type"] not in self.enemy_preview_cache:
                try: self.enemy_preview_cache[e["type"]] = self.enemy_sprite_loader.preview(e["type"], 36)
                except (OSError, pygame.error, RuntimeError): self.enemy_preview_cache[e["type"]] = None
            sprite = self.enemy_preview_cache[e["type"]]
            if sprite is not None:
                self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            else:
                pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
                self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
            if self.show_overlays:
                host = next((platform for platform in self._required_doc_value("platforms") if platform["id"] == e.get("platform")), None)
                if host:
                    y_line = rect.centery
                    pygame.draw.line(self.screen, (255, 235, 155), (round(canvas.left+(host["x"]-self.camera_x)*self.zoom), y_line), (round(canvas.left+(host["x"]+host["w"]-self.camera_x)*self.zoom), y_line), 1)
        for i, item in enumerate(self.doc.get("movable_objects", [])):
            pos = screen_rect(float(item["x"]) - float(item.get("w", 32)) / 2,
                              float(item["y"]) - float(item.get("h", 32)) / 2,
                              float(item.get("w", 32)), float(item.get("h", 32)))
            pygame.draw.rect(self.screen, (183, 142, 235), pos, border_radius=5)
            pygame.draw.rect(self.screen, (238, 224, 255), pos, 2, border_radius=5)
            for stop in item.get("stops", []):
                if len(stop) == 2:
                    stop_pos = screen_rect(float(stop[0]) - 4, float(stop[1]) - 4, 8, 8)
                    pygame.draw.circle(self.screen, (226, 190, 255), stop_pos.center, max(3, stop_pos.width // 2), 1)
                    pygame.draw.line(self.screen, (161, 130, 205), pos.center, stop_pos.center, 1)
            if ("movable_objects", i) in self.selected_items or self.selected == ("movable_objects", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(item.get("id", "movable"))[:18], True, (230, 210, 255)), (pos.right + 3, pos.top))
        for i, field in enumerate(self.doc.get("movable_fields", [])):
            centre = screen_rect(float(field["x"]) - 4, float(field["y"]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (183, 132, 255), centre, radius, 1)
            pygame.draw.circle(self.screen, (225, 203, 255), centre, max(4, round(5 * self.zoom)), 2)
            if ("movable_fields", i) in self.selected_items or self.selected == ("movable_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, zone in enumerate(self.doc.get("current_zones", [])):
            rect = screen_rect(float(zone["x"]), float(zone["y"]), float(zone["w"]), float(zone["h"]))
            pygame.draw.rect(self.screen, (82, 170, 230), rect, 2, border_radius=4)
            if ("current_zones", i) in self.selected_items or self.selected == ("current_zones", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(zone.get("id", "current"))[:18], True, (170, 220, 255)), (rect.x + 3, rect.y + 3))
        profile = self.doc.get("surface_profile")
        if isinstance(profile, dict):
            waterline = screen_rect(0, float(profile.get("waterline_y", 0)), float(self._required_doc_value('width')), 2)
            pygame.draw.line(self.screen, (95, 220, 235), waterline.topleft, waterline.topright, 2)
            for index, hole in enumerate(profile.get("holes", [])):
                opening = screen_rect(float(hole.get("x", 0)), float(hole.get("y", 0)), float(hole.get("w", 0)), float(hole.get("h", 0)))
                pygame.draw.rect(self.screen, (255, 220, 130), opening, 2)
                if (("surface_openings", index) in self.selected_items
                        or self.selected == ("surface_openings", index)):
                    pygame.draw.rect(self.screen, (255, 255, 255), opening, 3)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(hole.get("id", "opening")), True, (255, 220, 130)), opening.topleft)
        for i, surface in enumerate(self.doc.get("echo_surfaces", [])):
            rect = screen_rect(float(surface["x"]), float(surface["y"]), float(surface["w"]), float(surface["h"]))
            pygame.draw.rect(self.screen, (180, 155, 225), rect, 2)
            if ("echo_surfaces", i) in self.selected_items or self.selected == ("echo_surfaces", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        predator_profile = self.doc.get("predator_prey", {})
        if isinstance(predator_profile, dict):
            for i, occluder in enumerate(predator_profile.get("occluders", [])):
                rect = screen_rect(float(occluder["x"]), float(occluder["y"]), float(occluder["w"]), float(occluder["h"]))
                pygame.draw.rect(self.screen, (205, 155, 112), rect, 2)
                pygame.draw.line(self.screen, (205, 155, 112), rect.topleft, rect.bottomright, 1)
                pygame.draw.line(self.screen, (205, 155, 112), rect.topright, rect.bottomleft, 1)
                if ("predator_prey_occluders", i) in self.selected_items or self.selected == ("predator_prey_occluders", i):
                    pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(5, 5), 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(occluder.get("id", "hunt-occluder"))[:18], True, (235, 190, 145)), rect.topleft)
            for i, refuge in enumerate(predator_profile.get("refuges", [])):
                rect = screen_rect(float(refuge["x"]), float(refuge["y"]), float(refuge["w"]), float(refuge["h"]))
                pygame.draw.rect(self.screen, (82, 192, 154), rect, 2, border_radius=5)
                pygame.draw.rect(self.screen, (144, 241, 196), rect.inflate(-8, -8), 1, border_radius=4)
                if ("predator_prey_refuges", i) in self.selected_items or self.selected == ("predator_prey_refuges", i):
                    pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(5, 5), 2, border_radius=5)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(refuge.get("id", "prey-refuge"))[:18], True, (160, 245, 205)), rect.topleft)
            species_by_id = {
                str(species.get("species_id")): str(species.get("ecosystem_role", "creature"))
                for species in predator_profile.get("species", []) if isinstance(species, dict)
            }
            for i, actor in enumerate(predator_profile.get("roster", [])):
                point = screen_rect(float(actor["x"]) - 1, float(actor["y"]) - 1, 2, 2).center
                role = species_by_id.get(str(actor.get("species_id")), "creature")
                colour = (245, 145, 128) if role == "predator" else (125, 225, 214)
                radius = max(6, round(9 * self.zoom))
                if role == "predator":
                    pygame.draw.polygon(self.screen, colour, [
                        (point[0], point[1] - radius), (point[0] + radius, point[1] + radius),
                        (point[0] - radius, point[1] + radius),
                    ])
                else:
                    pygame.draw.ellipse(self.screen, colour, pygame.Rect(point[0]-radius, point[1]-radius//2, radius*2, radius))
                if not actor.get("active", True):
                    pygame.draw.circle(self.screen, (160, 168, 177), point, radius + 3, 1)
                if ("predator_prey_roster", i) in self.selected_items or self.selected == ("predator_prey_roster", i):
                    pygame.draw.circle(self.screen, (255, 255, 255), point, radius + 5, 2)
                if self.show_overlays:
                    label = self.small.render(str(actor.get("id", "creature"))[:18], True, (229, 244, 241))
                    self.screen.blit(label, (point[0] + radius + 3, point[1] - 8))
        self._draw_profile_authoring(screen_rect)
        network = self.doc.get("light_network", {})
        # Show the same bounded ray solution used by the custom runtime.
        mirror_states = {
            str(device.get("id")): device.get("initial_state", False)
            for device in self.doc.get("puzzle_devices", []) if isinstance(device, dict)
        }
        movable_by_id = {
            str(item.get("id")): item for item in self.doc.get("movable_objects", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        }
        preview_obstacles = []
        for obstacle in network.get("obstacles", []):
            object_id = str(obstacle.get("object_id", ""))
            movable = movable_by_id.get(object_id)
            if movable is not None:
                width, height = float(movable.get("w", 32)), float(movable.get("h", 32))
                preview_obstacles.append({
                    "id": object_id,
                    "x": float(movable.get("x", 0)) - width / 2,
                    "y": float(movable.get("y", 0)) - height / 2,
                    "w": width, "h": height,
                    "blocksLight": obstacle.get("blocksLight", True),
                })
            elif all(key in obstacle for key in ("x", "y", "w", "h")):
                preview_obstacles.append(dict(obstacle))
        preview = trace_light_network(network, mirror_states, preview_obstacles)
        for segment in preview["segments"]:
            start = screen_rect(float(segment["from"][0]), float(segment["from"][1]), 1, 1).center
            end = screen_rect(float(segment["to"][0]), float(segment["to"][1]), 1, 1).center
            try:
                beam_colour = pygame.Color(str(segment.get("colour", "#9feaff")))
                beam_colour.a = 190
            except ValueError:
                beam_colour = pygame.Color("#9feaff")
            pygame.draw.line(self.screen, beam_colour, start, end,
                             max(1, round(float(segment.get("width", 4.0)) * self.zoom)))
        for i, source in enumerate(network.get("sources", [])):
            origin = screen_rect(float(source.get("x", 0)) - 5, float(source.get("y", 0)) - 5, 10, 10).center
            direction = source.get("direction", [1.0, 0.0])
            try:
                dx, dy = float(direction[0]), float(direction[1])
                magnitude = math.hypot(dx, dy) or 1.0
                distance = min(float(source.get("maxDistance", 520)), 520.0)
                endpoint = screen_rect(
                    float(source.get("x", 0)) + dx / magnitude * distance - 1,
                    float(source.get("y", 0)) + dy / magnitude * distance - 1, 2, 2,
                ).center
                colour = pygame.Color(str(source.get("color", "#ffe28a")))
            except (TypeError, ValueError, IndexError):
                endpoint, colour = origin, pygame.Color("#ffe28a")
            pygame.draw.line(self.screen, colour, origin, endpoint, max(1, round(2 * self.zoom)))
            pygame.draw.circle(self.screen, colour, origin, max(5, round(7 * self.zoom)))
            if ("light_sources", i) in self.selected_items or self.selected == ("light_sources", i):
                pygame.draw.circle(self.screen, (255, 255, 255), origin, max(9, round(11 * self.zoom)), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(source.get("id", "light"))[:18], True, (255, 230, 160)), (origin[0] + 8, origin[1] - 14))
        for key, section, colour in (("light_mirrors", "mirrors", (135, 205, 255)),
                                     ("light_receivers", "receivers", (130, 245, 190))):
            for i, item in enumerate(network.get(section, [])):
                centre = screen_rect(float(item.get("x", 0)) - 4, float(item.get("y", 0)) - 4, 8, 8).center
                radius = max(5, round(float(item.get("radius", 20)) * self.zoom))
                if key == "light_mirrors":
                    pygame.draw.circle(self.screen, colour, centre, radius, 3)
                    pygame.draw.line(self.screen, colour, (centre[0]-radius, centre[1]),
                                     (centre[0]+radius, centre[1]), 2)
                    device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                   if entry.get("id") == item.get("deviceId")), {})
                    state = device.get("initial_state", 0)
                    normals = item.get("normals", [])
                    if type(state) is int and 0 <= state < len(normals):
                        normal = normals[state]
                        try:
                            nx, ny = (float(normal.get("x")), float(normal.get("y"))) if isinstance(normal, dict) else (float(normal[0]), float(normal[1]))
                            length = math.hypot(nx, ny)
                            if length > 1e-8:
                                handle = (round(centre[0] + nx / length * max(28, radius * 1.8)),
                                          round(centre[1] + ny / length * max(28, radius * 1.8)))
                                pygame.draw.line(self.screen, (255, 235, 155), centre, handle, 2)
                                pygame.draw.circle(self.screen, (255, 235, 155), handle, 6)
                        except (TypeError, ValueError, IndexError, KeyError):
                            pass
                else:
                    pygame.draw.rect(self.screen, colour,
                                     pygame.Rect(centre[0]-radius, centre[1]-radius, radius*2, radius*2),
                                     3, border_radius=4)
                    pygame.draw.circle(self.screen, colour, centre, max(2, radius//3))
                if (key, i) in self.selected_items or self.selected == (key, i):
                    pygame.draw.circle(self.screen, (255, 255, 255), centre, radius+5, 2)
                if self.show_overlays:
                    label = item.get("deviceId", item.get("id", key))
                    self.screen.blit(self.small.render(str(label)[:18], True, colour),
                                     (centre[0] + radius + 3, centre[1] - 8))
        for i, obstacle in enumerate(network.get("obstacles", [])):
            if "object_id" in obstacle or not all(key in obstacle for key in ("x", "y", "w", "h")):
                continue
            rect = screen_rect(float(obstacle["x"]), float(obstacle["y"]),
                               float(obstacle["w"]), float(obstacle["h"]))
            selected = ("light_obstacles", i) in self.selected_items or self.selected == ("light_obstacles", i)
            pygame.draw.rect(self.screen, (255, 170, 90) if selected else (220, 130, 70), rect, 2)
            spacing = max(8, round(12 * self.zoom))
            for offset in range(-rect.height, rect.width, spacing):
                x1 = max(rect.left, rect.left + offset)
                y1 = max(rect.top, rect.top - offset)
                x2 = min(rect.right, rect.left + offset + rect.height)
                y2 = min(rect.bottom, rect.top + rect.height + offset)
                if x1 <= x2 and y1 <= y2:
                    pygame.draw.line(self.screen, (205, 135, 85), (x1, y1), (x2, y2), 1)
            if selected:
                pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(6, 6), 1)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(obstacle.get("id", "light blocker"))[:18], True,
                                                    (255, 205, 155)), (rect.left + 3, rect.top + 3))
        for i, prism in enumerate(network.get("prisms", [])):
            centre = screen_rect(float(prism.get("x", 0)) - 4,
                                 float(prism.get("y", 0)) - 4, 8, 8).center
            radius = max(7, round(float(prism.get("radius", 22.0)) * self.zoom))
            points = [
                (centre[0], centre[1] - radius),
                (centre[0] + radius, centre[1]),
                (centre[0], centre[1] + radius),
                (centre[0] - radius, centre[1]),
            ]
            pygame.draw.polygon(self.screen, (228, 163, 255), points, 2)
            pygame.draw.line(self.screen, (130, 224, 255),
                             (centre[0] - radius // 2, centre[1] + radius // 2),
                             (centre[0] + radius // 2, centre[1] - radius // 2), 2)
            if ("light_prisms", i) in self.selected_items or self.selected == ("light_prisms", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, radius + 5, 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(prism.get("id", "prism"))[:18], True,
                                                    (235, 205, 255)),
                                 (centre[0] + radius + 3, centre[1] - 8))
        station = self.doc.get("objective", {}).get("boss_station")
        if isinstance(station, dict):
            sx, sy = float(station.get("x", 0.0)), float(station.get("y", 0.0))
            radius = max(8.0, float(station.get("radius", 32.0)))
            centre = screen_rect(sx - 2, sy - 2, 4, 4).center
            ring_radius = max(5, round(radius * self.zoom))
            pygame.draw.circle(self.screen, (255, 190, 96), centre, ring_radius, 2)
            pygame.draw.circle(self.screen, (255, 235, 180), centre, max(4, round(7 * self.zoom)), 2)
            pygame.draw.line(self.screen, (255, 220, 150),
                             (centre[0] - 8, centre[1]), (centre[0] + 8, centre[1]), 2)
            pygame.draw.line(self.screen, (255, 220, 150),
                             (centre[0], centre[1] - 8), (centre[0], centre[1] + 8), 2)
            if self.selected == ("boss_station", 0) or ("boss_station", 0) in self.selected_items:
                pygame.draw.circle(self.screen, (255, 255, 255), centre, ring_radius + 5, 2)
                radius_handle = pygame.Rect(centre[0] + ring_radius - 5, centre[1] - 5, 10, 10)
                pygame.draw.rect(self.screen, (255, 232, 180), radius_handle)
                pygame.draw.rect(self.screen, (112, 76, 43), radius_handle, 1)
            if self.show_overlays:
                label = self.small.render("Boss station", True, (255, 226, 170))
                self.screen.blit(label, (centre[0] + ring_radius + 4, centre[1] - 9))
        for i, field in enumerate(self.doc.get("ecosystem_fields", [])):
            centre = screen_rect(float(field["center"][0]) - 4, float(field["center"][1]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (95, 220, 195), centre, radius, 1)
            pygame.draw.circle(self.screen, (180, 255, 232), centre, max(4, round(5 * self.zoom)), 2)
            if ("ecosystem_fields", i) in self.selected_items or self.selected == ("ecosystem_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, field in enumerate(self.doc.get("kelp_fields", [])):
            rect = screen_rect(
                float(field["x"]), float(field["y"]),
                float(field["w"]), float(field["h"]),
            )
            pygame.draw.rect(self.screen, (126, 202, 119), rect, 2, border_radius=5)
            if ("kelp_fields", i) in self.selected_items or self.selected == ("kelp_fields", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                label = str(field.get("id", "kelp"))[:18]
                self.screen.blit(self.small.render(label, True, (190, 239, 170)), (rect.left + 3, rect.top - 17))
        for i, device in enumerate(self.doc.get("puzzle_devices", [])):
            pos = screen_rect(device["x"] - 10, device["y"] - 10, 20, 20)
            pygame.draw.circle(self.screen, (104, 221, 235), pos.center, max(6, pos.width // 2), 3)
            pygame.draw.circle(self.screen, (235, 248, 255), pos.center, max(2, pos.width // 5))
            if ("puzzle_devices", i) in self.selected_items or self.selected == ("puzzle_devices", i):
                pygame.draw.circle(self.screen, (255, 255, 255), pos.center, max(9, pos.width // 2 + 3), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(device.get("label", device["id"])[:18], True, (205, 240, 250)), (pos.right + 3, pos.top))
        # Imported campaign devices use a distinct amber marker: these are
        # editable authored inventory records, not generic runtime switches.
        for i, device in enumerate(self.doc.get("authored_puzzle", {}).get("devices", [])):
            pos = screen_rect(float(device.get("x", 0)) - 9, float(device.get("y", 0)) - 9, 18, 18)
            pygame.draw.rect(self.screen, (238, 174, 76), pos, 2, border_radius=3)
            pygame.draw.circle(self.screen, (255, 224, 160), pos.center, max(2, pos.width // 5))
            if ("authored_puzzle_devices", i) in self.selected_items or self.selected == ("authored_puzzle_devices", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=4)
            if self.show_overlays:
                label = device.get("label", device.get("id", "device"))
                self.screen.blit(self.small.render(str(label)[:18], True, (255, 215, 150)), (pos.right + 3, pos.top))
        for i, c in enumerate(self.doc.get("collectibles", [])):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        flora_palette = {
            "fan-coral": ((218, 112, 129), (255, 190, 166)),
            "sea-anemone": ((178, 113, 174), (242, 188, 219)),
            "reef-sponge": ((220, 159, 83), (255, 218, 142)),
            "temple-kelp": ((135, 142, 84), (208, 190, 126)),
            "stone-anemone": ((167, 130, 104), (224, 193, 157)),
            "ruin-sponge": ((170, 125, 86), (218, 179, 126)),
            "abyss-vine": ((72, 120, 139), (145, 203, 206)),
            "ghost-coral": ((113, 151, 174), (194, 224, 231)),
            "void-sponge": ((91, 94, 143), (159, 166, 214)),
            "giant-kelp": ((53, 133, 104), (128, 196, 128)),
            "ribbon-grass": ((69, 151, 125), (153, 213, 159)),
            "kelp-bloom": ((177, 164, 83), (231, 218, 139)),
            "ice-algae": ((92, 163, 174), (181, 232, 229)),
            "frost-kelp": ((104, 161, 185), (197, 231, 239)),
            "snow-anemone": ((155, 190, 204), (231, 246, 249)),
            "vent-tubeweed": ((170, 89, 73), (237, 158, 111)),
            "sulfur-fan": ((177, 154, 77), (233, 213, 130)),
            "thermal-moss": ((108, 146, 104), (177, 204, 129)),
            "rune-kelp": ((73, 125, 132), (160, 205, 185)),
            "aurora-reed": ((92, 151, 172), (174, 218, 218)),
            "fjord-bloom": ((148, 121, 177), (217, 192, 230)),
        }
        for i, d in enumerate(self.doc.get("decorations", [])):
            kind = str(d.get("kind", ""))
            selected = ("decorations", i) in self.selected_items or self.selected == ("decorations", i)
            if kind.startswith("flora-"):
                body, tip = flora_palette.get(kind.removeprefix("flora-"), ((82, 191, 157), (165, 225, 190)))
                scale = max(0.35, min(4.0, float(d.get("scale", 1.0)))) * self.zoom
                base_x = round(canvas.left + (float(d["x"]) - self.camera_x) * self.zoom)
                base_y = round(canvas.top + (float(d["y"]) - self.camera_y) * self.zoom)
                height = max(8, round(54 * scale))
                width = max(2, round(5 * scale))
                sway = round(math.sin(float(d["x"]) * 0.002) * 3 * scale)
                pygame.draw.line(self.screen, body, (base_x, base_y), (base_x + sway, base_y - height), width)
                for branch in (-1, 0, 1):
                    end_x = base_x + sway + round(branch * 12 * scale)
                    end_y = base_y - round(height * (0.58 + 0.12 * (branch + 1)))
                    pygame.draw.line(self.screen, body, (base_x + sway // 2, base_y - height // 2),
                                     (end_x, end_y), max(1, width - 1))
                    leaf = pygame.Rect(end_x - round(7 * scale), end_y - round(4 * scale),
                                       max(4, round(14 * scale)), max(3, round(8 * scale)))
                    pygame.draw.ellipse(self.screen, tip, leaf)
                pygame.draw.circle(self.screen, tip, (base_x + sway, base_y - height), max(2, round(3 * scale)))
                bounds = pygame.Rect(base_x - round(24 * scale), base_y - height - round(8 * scale),
                                     max(1, round(48 * scale)), height + round(12 * scale))
                if selected:
                    pygame.draw.rect(self.screen, (255, 255, 255), bounds, 1)
            elif kind.startswith("friendly-"):
                friendly_palette = {
                    "reef-seahorse": (235, 174, 105), "bubble-ray": (112, 205, 215),
                    "ruin-shrimp": (225, 147, 103), "ruin-turtle": (116, 174, 126),
                    "abyss-jelly": (137, 130, 205), "echo-squid": (105, 166, 188),
                    "kelp-seahorse": (128, 191, 112), "leaf-ray": (115, 184, 145),
                    "ice-seal": (190, 218, 231), "snow-jelly": (177, 219, 240),
                    "vent-crab": (211, 125, 91), "glow-squid": (111, 183, 177),
                    "rune-fox": (203, 147, 100), "aurora-ray": (117, 177, 208),
                    "reef-octopus": (194, 125, 172), "ruin-seahorse": (194, 158, 102),
                    "glass-eel": (93, 177, 190), "kelp-otter": (145, 117, 83),
                    "ice-penguin": (55, 82, 112), "vent-shrimp": (229, 119, 89),
                    "fjord-whale": (94, 139, 173),
                }
                colour = friendly_palette.get(kind.removeprefix("friendly-"), (83, 190, 157))
                scale = max(0.35, min(4.0, float(d.get("scale", 1.0)))) * self.zoom
                centre = (round(canvas.left + (float(d["x"]) - self.camera_x) * self.zoom),
                          round(canvas.top + (float(d["y"]) - self.camera_y) * self.zoom))
                radius = max(5, round(12 * scale))
                pygame.draw.ellipse(self.screen, (8, 29, 45),
                                    pygame.Rect(centre[0]-radius-3, centre[1]-radius//2-3,
                                                2*radius+6, radius+6))
                if kind.endswith("-ray"):
                    pygame.draw.polygon(self.screen, colour, [
                        (centre[0]-radius*2, centre[1]), (centre[0], centre[1]-radius),
                        (centre[0]+radius*2, centre[1]), (centre[0], centre[1]+radius),
                    ])
                elif "jelly" in kind or "squid" in kind:
                    pygame.draw.circle(self.screen, colour, centre, radius)
                    for offset in (-1, 0, 1):
                        x = centre[0] + offset * max(2, radius//2)
                        pygame.draw.line(self.screen, colour, (x, centre[1]+radius-1),
                                         (x+offset*2, centre[1]+radius*2), max(1, round(scale)))
                else:
                    body = pygame.Rect(centre[0]-radius, centre[1]-radius//2,
                                       radius*2, radius)
                    pygame.draw.ellipse(self.screen, colour, body)
                    pygame.draw.polygon(self.screen, colour, [
                        (centre[0]-radius, centre[1]), (centre[0]-radius*2, centre[1]-radius),
                        (centre[0]-radius*2, centre[1]+radius),
                    ])
                    pygame.draw.circle(self.screen, (248, 247, 221),
                                       (centre[0]+radius//2, centre[1]-1), max(2, radius//5))
                bounds = pygame.Rect(centre[0]-radius*2-4, centre[1]-radius*2-4,
                                     radius*4+8, radius*4+8)
                if selected:
                    pygame.draw.rect(self.screen, (255, 255, 255), bounds, 1)
            else:
                pos = screen_rect(d["x"], d["y"], 18, 24)
                pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
                if selected:
                    pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        start = screen_rect(self._required_doc_value("start")["x"], self._required_doc_value("start")["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self._required_doc_value("exit")
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        boss = self.doc.get("boss")
        if boss:
            boss_id = boss.get("id", "")
            if boss_id not in self.boss_preview_cache:
                try: self.boss_preview_cache[boss_id] = self.boss_sprite_loader.preview(boss_id, 64)
                except (OSError, pygame.error, RuntimeError): self.boss_preview_cache[boss_id] = None
            sprite = self.boss_preview_cache[boss_id]
            boss_pos = screen_rect(max(0, self._required_doc_value('width')-100), 400, 48, 48)
            if sprite is not None: self.screen.blit(sprite, sprite.get_rect(center=boss_pos.center))
            else: pygame.draw.circle(self.screen, (173, 125, 218), boss_pos.center, 20, 3)
        if self.selected:
            selected_bounds = self.object_bounds(*self.selected)
            if selected_bounds and (self.selected[0] == "exit" or self.selected[0] in {"platforms", "hazards", "predator_prey_refuges"}):
                left = canvas.left + (selected_bounds.left-self.camera_x)*self.zoom
                right = canvas.left + (selected_bounds.right-self.camera_x)*self.zoom
                top = canvas.top + (selected_bounds.top-self.camera_y)*self.zoom
                bottom = canvas.top + (selected_bounds.bottom-self.camera_y)*self.zoom
                handle_points = [(left,top),((left+right)/2,top),(right,top),(right,(top+bottom)/2),
                                 (right,bottom),((left+right)/2,bottom),(left,bottom),(left,(top+bottom)/2)]
                for hx, hy in handle_points:
                    pygame.draw.rect(self.screen, (250,250,250), pygame.Rect(hx-4,hy-4,8,8))
                if self.selected[0] == "platforms":
                    pygame.draw.circle(self.screen, (255, 215, 120), (round((left+right)/2), round(top-20)), 5)
        if self.placement_start and self.placement_end:
            left = canvas.left + (min(self.placement_start[0], self.placement_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.placement_start[1], self.placement_end[1])-self.camera_y)*self.zoom
            width = max(1, abs(self.placement_end[0]-self.placement_start[0])*self.zoom)
            height = max(1, abs(self.placement_end[1]-self.placement_start[1])*self.zoom)
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(left, top, width, height), 2)
        if self.box_start and self.box_end:
            left = canvas.left + (min(self.box_start[0], self.box_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.box_start[1], self.box_end[1])-self.camera_y)*self.zoom
            width = abs(self.box_end[0]-self.box_start[0])*self.zoom
            height = abs(self.box_end[1]-self.box_start[1])*self.zoom
            pygame.draw.rect(self.screen, (150, 225, 255), pygame.Rect(left, top, width, height), 1)
        if self.show_overlays:
            self.screen.blit(self.small.render("Jump reach · camera viewport · patrol ranges · platform IDs", True, (240, 240, 210)), (canvas.left+8, canvas.top+8))
            cursor_x = canvas.left + (self.cursor_world[0]-self.camera_x)*self.zoom
            cursor_y = canvas.top + (self.cursor_world[1]-self.camera_y)*self.zoom
            pygame.draw.circle(self.screen, (180, 225, 245), (round(cursor_x), round(cursor_y)), max(1, round(200*self.zoom)), 1)
            pygame.draw.rect(self.screen, (180, 225, 245), (round(cursor_x-480*self.zoom), round(cursor_y-270*self.zoom), round(960*self.zoom), round(540*self.zoom)), 1)
            if self.doc.get("boss"):
                arena = next((p for p in reversed(self._required_doc_value("platforms")) if not p.get("one_way")), None)
                if arena:
                    arena_rect = screen_rect(arena["x"], arena["y"], arena["w"], 210)
                    pygame.draw.rect(self.screen, (255, 190, 130), arena_rect, 2)
        if self.show_minimap:
            mini = pygame.Rect(canvas.right-150, canvas.bottom-55, 140, 45)
            pygame.draw.rect(self.screen, (8, 20, 32), mini)
            scale = mini.width / max(1, self._required_doc_value('width'))
            y_scale = mini.height / max(1, self._required_doc_value('height'))
            for platform in self._required_doc_value("platforms"):
                pygame.draw.rect(self.screen, (210, 150, 120), (mini.x+platform["x"]*scale, mini.y+platform["y"]*y_scale, max(1,platform["w"]*scale), max(1,platform["h"]*y_scale)))
            view = pygame.Rect(mini.x+self.camera_x*scale, mini.y+self.camera_y*y_scale, max(2,canvas.width/self.zoom*scale), max(2,canvas.height/self.zoom*y_scale))
            pygame.draw.rect(self.screen, (240, 240, 240), view, 1)
        self._draw_canvas_scrollbars(canvas)

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New   Ctrl+O Open   Ctrl+S Save   Ctrl+Shift+S Save As",
            "Ctrl+I Import   Ctrl+Z/Y Undo/Redo   Ctrl+C/X/V Copy/Cut/Paste   Ctrl+D Duplicate",
            "Ctrl+A Select all   Delete Remove   Arrows Nudge · Shift=10× · Alt=1px",
            "G Grid   Shift+G Grid size   S Snap   +/-/0 Zoom   Wheel zooms to cursor",
            "Drag the canvas edge scrollbars to pan; click a track to jump to that area",
            "Home Start   End Exit   I/J/K/L Cursor   Enter Place   Tab/Shift+Tab Cycle objects",
            "1–8 Palette groups   [ ] Cycle items   Ctrl+K Search palette   P Edit string property",
            "Shift-click multi-select   Drag empty canvas box-selects   Drag handles resizes",
            "Drag platforms/hazards/exit to size   Drag rotate knob (Shift = free angle)",
            "F5 Play-test   Shift+F5 cursor/checkpoint   F6 Validation   F7 Overlays   F8 Mini-map   F9 Draw order (↑/↓, Enter, Esc)",
            "Shift+A Align left   Shift+D Distribute horizontally   Inspector has more align actions",
            "PageUp/PageDown move selection in draw order · Right-click offers front/back/step actions",
            "Ctrl+Tab focuses inspector · Tab cycles fields · Arrows adjust · Space toggles · Enter selects",
            "F10 or Alt+letter opens menus · ↑/↓ navigate · Enter activate · Esc close",
            "Ctrl+Plus/Minus changes UI scale (saved); Ctrl+0 resets it",
            "F1 or ? Close this help   Esc Clear selection / return from test",
        )
        panel = pygame.Rect(60, 55, min(1120, sw - 120), min(590, sh - 90))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 18 + index * 34))

    def _draw_level_thumbnail(self, filename: str, rect: pygame.Rect) -> None:
        cached = self.browser_thumbnail_cache.get(filename)
        if cached:
            surface, name, description = cached
            self.screen.blit(surface, rect)
            pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
            self.screen.blit(self.small.render(name[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
            self.screen.blit(self.small.render(description[:38],True,(195,210,220)),(rect.x,rect.bottom+23))
            return
        try:
            directory = Path(__file__).resolve().parents[2] / "custom_levels"
            doc = load_level(directory / filename)
        except (OSError, ValueError, TypeError, KeyError) as error:
            pygame.draw.rect(self.screen, (16, 25, 38), rect, border_radius=5)
            self.screen.blit(self.small.render(f"Preview unavailable: {str(error)[:28]}", True, (255,170,150)), (rect.x+8,rect.y+8))
            return
        surface = pygame.Surface(rect.size)
        try:
            top = pygame.Color(doc.get("background", {}).get("top", "#0b7189"))
            bottom = pygame.Color(doc.get("background", {}).get("bottom", "#43c6ac"))
        except ValueError:
            top, bottom = pygame.Color("#0b7189"), pygame.Color("#43c6ac")
        for y in range(rect.height):
            t = y/max(1,rect.height-1)
            colour = tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
            pygame.draw.line(surface, colour, (0,y), (rect.width,y))
        margin = 8
        scale = min((rect.width-2*margin)/max(1,doc["width"]), (rect.height-2*margin)/max(1,doc["height"]))
        world_w, world_h = doc["width"]*scale, doc["height"]*scale
        ox, oy = (rect.width-world_w)/2, (rect.height-world_h)/2
        def box(x: float, y: float, w: float, h: float) -> pygame.Rect:
            return pygame.Rect(round(ox+x*scale),round(oy+y*scale),max(1,round(w*scale)),max(1,round(h*scale)))
        try: terrain = pygame.Color(doc.get("theme",{}).get("terrain","#a94f54"))
        except ValueError: terrain = pygame.Color("#a94f54")
        for platform in doc.get("platforms",[]): pygame.draw.rect(surface,terrain,box(platform["x"],platform["y"],platform["w"],platform["h"]))
        for hazard in doc.get("hazards",[]): pygame.draw.rect(surface,(235,100,100),box(hazard["x"],hazard["y"],hazard["w"],hazard["h"]))
        for enemy in doc.get("enemies",[]): pygame.draw.circle(surface,(235,145,120),box(enemy["x"],enemy["y"],24,24).center,max(2,round(5*scale)))
        for item in doc.get("collectibles",[]): pygame.draw.circle(surface,(255,220,120),box(item["x"],item["y"],18,18).center,max(2,round(4*scale)))
        exit_box = doc["exit"]
        pygame.draw.rect(surface,(110,245,190),box(exit_box["x"],exit_box["y"],exit_box["w"],exit_box["h"]),1)
        start = doc["start"]
        pygame.draw.circle(surface,(130,210,255),box(start["x"],start["y"],12,12).center,max(2,round(4*scale)))
        self.browser_thumbnail_cache[filename] = (surface.copy(), doc.get("name",filename), doc.get("description",""))
        self.screen.blit(surface,rect)
        pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
        self.screen.blit(self.small.render(doc.get("name",filename)[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
        self.screen.blit(self.small.render(doc.get("description","")[:38],True,(195,210,220)),(rect.x,rect.bottom+23))

    def _draw_error_screen(self) -> None:
        self.screen.fill((24, 30, 42))
        title = self.font.render("The editor encountered an unexpected error", True, (255, 190, 130))
        self.screen.blit(title, (32, 32))
        lines = [
            "Your window is still open. A recovery copy was attempted.",
            "Press C to copy diagnostic details, or Q / close to exit.",
            *self.fatal_error.splitlines()[-18:],
        ]
        for index, line in enumerate(lines):
            surface = self.small.render(line[:150], True, (220, 226, 236))
            self.screen.blit(surface, (32, 78 + index * 22))
        pygame.display.flip()
