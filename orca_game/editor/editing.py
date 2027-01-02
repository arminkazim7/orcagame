"""Level editing commands, object placement and file workflows.

Requirements: OG-EDITOR-REQ-003, OG-EDITOR-REQ-005, OG-EDITOR-REQ-006, OG-EDITOR-REQ-009, OG-EDITOR-REQ-016.
"""
from __future__ import annotations

# Shared editor state remains on Editor; these mixins isolate cohesive workflows.
from .shared import *  # noqa: F401,F403


class EditorEditingMixin:
    def _perform_pending_action(self) -> None:
        if not self.pending_action: return
        action, payload = self.pending_action
        self.pending_action = None
        if action == "new":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.doc = normalize_document(new_document())
            self.path = None
            self._reset_recovery_for_document(None)
            self.selected = None
            self.selected_items.clear()
            self.history.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open" and payload:
            try:
                loaded = load_level(Path(payload))
            except (OSError, ValueError, TypeError, KeyError) as error:
                self.message = f"Could not open level: {error}"
            else:
                try: self.recovery_path.unlink(missing_ok=True)
                except OSError: pass
                self.doc = loaded
                self.path = Path(payload)
                self._reset_recovery_for_document(self.path)
                self.selected = None
                self.selected_items.clear()
                self.history.clear()
                self.dirty = False
                self.message = f"Opened {self.path.name}"
        elif action == "quit":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.running = False
        self.dialog = ""

    def _request_action(self, action: str, payload: str | None = None) -> None:
        if self.dirty:
            self.pending_action = (action, payload)
            self.dialog = "unsaved"
            self.dialog_text = "S Save · D Discard · C Cancel"
        else:
            self.pending_action = (action, payload)
            self._perform_pending_action()

    def _resolve_unsaved(self, choice: str) -> None:
        if choice == "c":
            self.pending_action = None
            self.dialog = ""
            return
        if choice == "d":
            self._perform_pending_action()
            return
        if choice == "s":
            if self.path is None:
                self.save_then_continue = True
                self.dialog = "save"
                self.dialog_text = "my-level.orcalevel.json"
            else:
                try:
                    save_level(self.path, self.doc)
                    self.recovery_path.unlink(missing_ok=True)
                except (OSError, ValueError) as error:
                    self.message = f"Could not save before continuing: {error}"
                    return
                self.dirty = False
                self._perform_pending_action()

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self.browser_thumbnail_cache.pop(self.path.name, None)
        self.recovery_path.unlink(missing_ok=True)
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        if self.pending_action and self.save_then_continue:
            self.save_then_continue = False
            self._perform_pending_action()

    def open_dialog(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "custom_levels"
        directory.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in directory.glob("*.orcalevel.json"))
        self.browser_index = 0
        self.browser_scroll = 0
        self.dialog, self.dialog_text = "open", ""

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if key == "current_zones" and field == "requires":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("Current zone requirements must be a JSON array.")
        elif key == "ecosystem_fields" and field in {"center", "targets", "when"}:
            value = json.loads(raw)
            if field == "center" and (not isinstance(value, list) or len(value) != 2):
                raise ValueError("Field center must be a JSON pair [x, y].")
            if field == "targets" and not isinstance(value, list):
                raise ValueError("Field targets must be a JSON array.")
        elif isinstance(original, bool):
            if raw.lower() not in {"true", "false"}:
                raise ValueError("Boolean properties accept true or false.")
            value = raw.lower() == "true"
        elif isinstance(original, float):
            value = float(raw)
        elif isinstance(original, int):
            value = int(raw)
        else:
            value = raw
        self.snapshot()
        item[field] = value
        self.message = f"Updated {field}"

    def _apply_level_property(self, expression: str) -> None:
        if "=" not in expression:
            raise ValueError("Level property format is field=value.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        if field in {"name", "author", "description", "realm"}:
            value = raw
            self.snapshot()
            self.doc[field] = value
        elif field in {"width", "height"}:
            value = int(raw)
            self.snapshot()
            self.doc[field] = value
        elif field == "objective":
            parts = raw.split(":")
            if parts[0] not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies", "complete_devices", "sequence_devices"}:
                raise ValueError("Unknown objective type.")
            value = {"type": parts[0]}
            if parts[0] == "collect_n":
                if len(parts) != 3: raise ValueError("Use collect_n:COUNT:badge|powerup|either")
                value.update({"count": int(parts[1]), "target": parts[2]})
            elif parts[0] == "complete_devices":
                if len(parts) != 2 or not parts[1]:
                    raise ValueError("Use complete_devices:device-id=true,other-id=2")
                required_states = []
                for entry in parts[1].split(","):
                    if "=" not in entry:
                        raise ValueError("Each device requirement must be id=true|false|INTEGER")
                    device_id, raw_state = (part.strip() for part in entry.split("=", 1))
                    if not device_id or not raw_state:
                        raise ValueError("Device IDs and required states cannot be empty")
                    if raw_state.lower() in {"true", "false"}:
                        expected = raw_state.lower() == "true"
                    else:
                        expected = int(raw_state)
                    required_states.append({"id": device_id, "state": expected})
                value["required_states"] = required_states
            elif parts[0] in {"sequence_devices", "complete_sequence"}:
                if len(parts) not in (2, 3) or not parts[1]:
                    raise ValueError("Use sequence_devices:device-a=true,device-b=2[:TIMEOUT_SECONDS]")
                steps = []
                for entry in parts[1].split(","):
                    if "=" not in entry:
                        raise ValueError("Each sequence step must be id=true|false|INTEGER")
                    device_id, raw_state = (part.strip() for part in entry.split("=", 1))
                    if not device_id or not raw_state:
                        raise ValueError("Sequence device IDs and states cannot be empty")
                    expected = raw_state.lower() == "true" if raw_state.lower() in {"true", "false"} else int(raw_state)
                    steps.append({"id": device_id, "state": expected})
                value["steps"] = steps
                if len(parts) == 3:
                    value["timeout_seconds"] = float(parts[2])
            self.snapshot()
            self.doc[field] = value
        elif field == "puzzle_devices":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("puzzle_devices must be a JSON array.")
            candidate = dict(self.doc)
            candidate["puzzle_devices"] = value
            errors = [issue for issue in validate_level(candidate) if issue.severity == "error"]
            if errors:
                raise ValueError(errors[0].message)
            self.snapshot()
            self.doc["puzzle_devices"] = value
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        elif field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.get("authored_puzzle", {})
            values = authored.get(section, {})
            if not isinstance(values, dict) or name not in values:
                raise ValueError(f"{field!r} is not present in the imported mechanic data.")
            original = values[name]
            if isinstance(original, bool):
                if raw.lower() not in {"true", "false"}:
                    raise ValueError("Boolean mechanic settings accept true or false.")
                value = raw.lower() == "true"
            elif isinstance(original, int) and not isinstance(original, bool):
                value = int(raw)
            elif isinstance(original, float):
                value = float(raw)
            elif isinstance(original, (dict, list)):
                value = json.loads(raw)
                if isinstance(original, dict) and not isinstance(value, dict):
                    raise ValueError("This mechanic setting must remain a JSON object.")
                if isinstance(original, list) and not isinstance(value, list):
                    raise ValueError("This mechanic setting must remain a JSON array.")
            else:
                value = raw
            self.snapshot()
            values[name] = value
        elif field.startswith("background.") and field.split(".", 1)[1] in {"top", "bottom"}:
            colour = raw.strip()
            if not colour.startswith("#") or len(colour) not in {4, 7}: raise ValueError("Use a hex colour such as #0b7189.")
            pygame.Color(colour)
            self.snapshot()
            self._required_doc_value("background")[field.split(".", 1)[1]] = colour
        elif field.startswith("theme.") and field.split(".", 1)[1] in {"terrain", "trim", "accent", "detail", "style"}:
            subfield = field.split(".", 1)[1]
            if subfield == "style" and raw not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
                raise ValueError("Unknown theme style.")
            if subfield != "style":
                if not raw.startswith("#") or len(raw) not in {4, 7}: raise ValueError("Use a hex colour such as #a94f54.")
                pygame.Color(raw)
            self.snapshot()
            self._required_doc_value("theme")[subfield] = raw
        else:
            raise ValueError("Editable fields: name, author, description, realm, width, height, objective, puzzle_devices (JSON), boss, background.top/bottom, theme.terrain/trim/accent/detail/style.")
        self.message = f"Updated level {field}"

    def playtest(self, *, from_cursor: bool = False) -> None:
        """Run the real Game and Renderer in this window without touching campaign stores."""
        issues = validate_level(self.doc)
        errors = [issue for issue in issues if issue.severity == "error"]
        if errors:
            first = errors[0]
            self.message = f"Play-test blocked: {first.message}"
            self.selected = self._selection_for_issue(first.object_id)
            self.selected_items = {self.selected} if self.selected else set()
            return
        from ..config import WINDOW_HEIGHT, WINDOW_WIDTH, TARGET_FPS
        from ..game import Game
        from ..renderer import Renderer

        try:
            world = to_campaign_level(self.doc)
            game = Game(
                custom_level=world,
                custom_objective=self.doc.get("objective", {"type": "reach_exit"}),
            )
        except (ValueError, TypeError, KeyError) as error:
            self.message = f"Play-test could not start: {error}"
            return

        if from_cursor:
            position = self.cursor_world
            if self.selected and self.selected[0] == "collectibles":
                item = self.doc.get("collectibles", [])[self.selected[1]]
                if item.get("kind") == "checkpoint":
                    position = (float(item["x"]), float(item["y"]))
            game.player.x, game.player.y = position
            game.player.vx = game.player.vy = 0.0
            game.camera.follow(game.player, game.partner)

        editor_window_size = self.screen.get_size()
        logical = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        renderer = Renderer()
        clock = pygame.time.Clock()
        game.input.release_all()
        self.message = "Play-test · Esc returns to editor"
        playing = True
        while playing and self.running and not game.level_complete:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    playing = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing = False
                    else:
                        game.input.press_key(pygame.key.name(event.key))
                elif event.type == pygame.KEYUP:
                    game.input.release_key(pygame.key.name(event.key))
                elif event.type == pygame.WINDOWFOCUSLOST:
                    game.input.release_all()
            dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
            if playing:
                game.update(dt)
                renderer.draw(logical, game)
                self.screen = pygame.display.get_surface() or self.screen
                window_size = self.screen.get_size()
                scaled = pygame.transform.smoothscale(logical, window_size)
                self.screen.blit(scaled, (0, 0))
                pygame.display.flip()
        game.stop()
        self.screen = pygame.display.set_mode(editor_window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.message = (
            "Play-test complete · campaign progress was not changed"
            if game.level_complete else "Returned from play-test · editor state restored"
        )

    def fix_boss_arena(self) -> bool:
        """Widen the last solid platform, or create one, for the selected boss."""
        boss = self.doc.get("boss")
        if not isinstance(boss, dict):
            self.message = "Choose a supported boss before fixing its arena."
            return False
        definition = BOSS_DEFINITIONS.get(boss.get("id"))
        if definition is None:
            self.message = "The selected boss has no supported arena definition."
            return False
        required_width = float(definition.width) + 40.0
        if required_width > float(self._required_doc_value('width')):
            self.message = "The world is too narrow for this boss arena."
            return False
        platform = next((item for item in reversed(self._required_doc_value("platforms"))
                         if not item.get("one_way", False)), None)
        if platform is not None and float(platform.get("w", 0)) > float(definition.width):
            self.message = "The boss arena platform is already wide enough."
            return False
        self.snapshot()
        if platform is None:
            platform = {
                "id": self._unique_id("platform"),
                "x": max(0.0, min(
                    float(self._required_doc_value('width')) - required_width,
                    float(self._required_doc_value("exit")["x"]) - required_width,
                )),
                "y": min(480.0, float(self._required_doc_value('height')) - 80.0),
                "w": required_width, "h": 80.0,
                "one_way": False, "angle": 0.0,
            }
            self._required_doc_value("platforms").append(platform)
        else:
            platform["w"] = required_width
            platform["x"] = max(0.0, min(
                float(platform["x"]), float(self._required_doc_value('width')) - required_width
            ))
        self.message = f"Boss arena fixed: last solid platform is now {required_width:g} px wide"
        return True

    def fix_start_onto_platform(self) -> bool:
        """Move the start marker onto the nearest solid platform."""
        platforms = [item for item in self._required_doc_value("platforms")
                     if not item.get("one_way", False) and float(item.get("w", 0)) > 66]
        if not platforms:
            self.message = "Add a solid platform wide enough for the player first."
            return False
        start = self._required_doc_value("start")
        platform = min(platforms, key=lambda item: abs(
            (float(item["x"]) + float(item["w"]) / 2) - float(start["x"])
        ))
        self.snapshot()
        margin = 33.0
        start["x"] = max(float(platform["x"]) + margin,
                         min(float(start["x"]), float(platform["x"]) + float(platform["w"]) - margin))
        start["y"] = float(platform["y"]) - 48.0
        self.selected = ("start", 0)
        self.selected_items = {self.selected}
        self.message = f"Moved player start onto {platform.get('id', 'nearest platform')}"
        return True

    def fix_enemy_platform(self) -> bool:
        """Attach the selected enemy to the nearest authored platform."""
        if not self.selected or self.selected[0] != "enemies":
            self.message = "Select an enemy with a missing platform reference first."
            return False
        enemies = self.doc.get("enemies", [])
        if not 0 <= self.selected[1] < len(enemies):
            return False
        platforms = self._required_doc_value("platforms")
        if not platforms:
            self.message = "Add a platform before attaching an enemy."
            return False
        enemy = enemies[self.selected[1]]
        ex, ey = float(enemy.get("x", 0)), float(enemy.get("y", 0))
        platform = min(platforms, key=lambda item: math.hypot(
            float(item["x"]) + float(item["w"]) / 2 - ex,
            float(item["y"]) - ey,
        ))
        self.snapshot()
        enemy["platform"] = platform["id"]
        self.message = f"Attached {enemy.get('id', 'enemy')} to {platform['id']}"
        return True

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "puzzle_devices",
            "movable_objects", "movable_fields", "ecosystem_fields", "current_zones",
            "echo_surfaces", "kelp_fields", "decorations",
        ):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        for index, item in enumerate(self.doc.get("surface_profile", {}).get("holes", [])):
            if item.get("id") == object_id:
                return "surface_openings", index
        # Decorations historically have no persisted IDs; validation uses a
        # stable one-based synthetic ID so their warnings remain actionable.
        if object_id.startswith("decoration-"):
            try:
                index = int(object_id.removeprefix("decoration-")) - 1
            except ValueError:
                index = -1
            if 0 <= index < len(self.doc.get("decorations", [])):
                return "decorations", index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        if self.doc.get("boss") and object_id == self.doc.get("boss").get("id"):
            return "boss", 0
        return None

    def select_all(self) -> None:
        # Keep Select All aligned with keyboard cycling so every drawable native
        # object can participate in copy, delete, and other multi-selection work.
        candidates: list[tuple[str, int]] = []

        def include(key: str, index: int) -> None:
            if self.object_bounds(key, index) is not None:
                candidates.append((key, index))

        collection_keys = (
            "platforms", "hazards", "enemies", "collectibles", "decorations",
            "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
            "gravity_fields", "current_zones", "echo_surfaces", "kelp_fields",
            "moving_platforms", "water_volumes",
        )
        for key in collection_keys:
            for index in range(len(self.doc.get(key, []))):
                include(key, index)
        for key in geometry.PROFILE_ARRAY_PATHS:
            for index in range(len(geometry.profile_collection(self.doc, key))):
                include(key, index)

        # Start and exit anchors are fixed in the level flow, but remain
        # part of keyboard traversal so every canvas-selectable object can
        # be reached without switching to the mouse.
        for key in ("start", "exit"):
            if isinstance(self.doc.get(key), dict):
                include(key, 0)

        for index in range(len(self.doc.get("surface_profile", {}).get("holes", []))):
            include("surface_openings", index)

        profile = self.doc.get("predator_prey", {})
        if isinstance(profile, dict):
            for key, section in (
                ("predator_prey_roster", "roster"),
                ("predator_prey_refuges", "refuges"),
                ("predator_prey_occluders", "occluders"),
            ):
                for index in range(len(profile.get(section, []))):
                    include(key, index)

        network = self.doc.get("light_network", {})
        if isinstance(network, dict):
            for key, section in (
                ("light_sources", "sources"),
                ("light_mirrors", "mirrors"),
                ("light_receivers", "receivers"),
                ("light_prisms", "prisms"),
                ("light_obstacles", "obstacles"),
            ):
                for index in range(len(network.get(section, []))):
                    include(key, index)

        for key in (*geometry.PROFILE_SINGLE_PATHS.keys(), *geometry.PROFILE_ARRAY_PATHS.keys(),
                    *geometry.PROFILE_ZONE_KEYS.keys()):
            for index in range(len(geometry.profile_collection(self.doc, key))):
                include(key, index)

        authored = self.doc.get("authored_puzzle", {})
        if isinstance(authored, dict):
            for index in range(len(authored.get("devices", []))):
                include("authored_puzzle_devices", index)

        # Start and exit anchors are first-class canvas objects and participate
        # in Select All (Tab traversal intentionally omits these fixed anchors).
        for key in ("start", "exit", "boss", "boss_station"):
            if key == "boss_station":
                present = isinstance(self.doc.get("objective", {}).get(key), dict)
            else:
                present = isinstance(self.doc.get(key), dict) and (
                    key != "boss" or self.doc.get(key) is not None
                )
            if present:
                include(key, 0)

        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def _selected_reference_ids(self, targets: set[tuple[str, int]]) -> set[str]:
        ids: set[str] = set()
        for key, index in targets:
            if key in {"light_sources", "light_mirrors", "light_receivers", "light_prisms", "light_obstacles"}:
                continue
            if key in geometry.PROFILE_ARRAY_PATHS or key in {
                "school_lure", "school_plate", "school_entity_current", "duet_cache",
            }:
                selected_item = geometry.profile_item(self.doc, key, index)
                if isinstance(selected_item, dict):
                    owned_fields = ["id"]
                    if key in {"campaign_fans", "campaign_deflectors", "campaign_pressure_pulses",
                               "school_route", "school_lure", "school_plate", "school_entity_current", "diver_plates", "companion_plates", "water_volumes"}:
                        owned_fields.append("device_id")
                    if key == "water_volumes":
                        owned_fields.append("hold_device_id")
                    if key == "school_plate":
                        owned_fields.append("cache_device_id")
                    if key == "duet_cache":
                        owned_fields.append("cache_device")
                    if key in {"campaign_deflectors"}:
                        owned_fields.append("receiver_id")
                    if key in {"campaign_root_weights", "campaign_anchors"}:
                        owned_fields.extend(("object_id", "plate_id"))
                    for field in owned_fields:
                        reference = selected_item.get(field)
                        if isinstance(reference, str) and reference:
                            ids.add(reference)
                    continue
            items = self.doc.get(key)
            if isinstance(items, list) and 0 <= index < len(items):
                object_id = items[index].get("id") if isinstance(items[index], dict) else None
                if isinstance(object_id, str):
                    ids.add(object_id)
            elif key == "boss" and self.doc.get("boss"):
                boss_id = self.doc["boss"].get("id")
                if isinstance(boss_id, str):
                    ids.add(boss_id)
        return ids

    def _reference_dependents(self, target_ids: set[str]) -> list[str]:
        references: list[str] = []
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        scalar_reference_keys = {"platform", "controller_id", "source_id", "object_id", "deviceId", "device_id", "requires_device_id", "receiver_id", "plate_id", "current_zone_id", "cache_device_id", "hold_device_id", "dawn_device", "dusk_device", "solo_switch_device", "cache_device"}
        list_reference_keys = {"object_ids", "steps", "puzzle_tags", "required_states"}
        dependency_keys = {"requires", "gate"}

        def visit(value: object, path: str = "", parent_key: str = "") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{path}.{key}" if path else key
                    if key in scalar_reference_keys and isinstance(child, str) and child in reference_ids:
                        references.append(child_path)
                    elif key in list_reference_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, str) and entry in reference_ids:
                                references.append(f"{child_path}[{index}]")
                            elif isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    elif key in dependency_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    visit(child, child_path, key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, f"{path}[{index}]", parent_key)

        for key, value in self.doc.items():
            if key not in {"platforms", "hazards", "enemies", "collectibles", "decorations",
                           "puzzle_devices", "movable_objects", "movable_fields", "current_zones",
                           "ecosystem_fields", "light_network", "objective", "gravity_fields", "kelp_fields", "pressure_profile", "predator_prey"}:
                continue
            visit(value, key)
        network = self.doc.get("light_network", {})
        for index, receiver in enumerate(network.get("receivers", [])):
            if isinstance(receiver, dict) and receiver.get("id") in target_ids:
                references.append(f"light_network.receivers[{index}].id")
        return sorted(set(references))

    def _detach_references(self, target_ids: set[str], *, preserve_selected: bool = False) -> None:
        platforms = self.doc.get("platforms", [])
        fallback = next((item.get("id") for item in platforms
                         if isinstance(item, dict) and item.get("id") not in target_ids), "")
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        for enemy in self.doc.get("enemies", []):
            if isinstance(enemy, dict) and enemy.get("platform") in target_ids:
                if fallback:
                    enemy["platform"] = fallback
                else:
                    enemy["__detach_for_delete__"] = True
        self.doc["enemies"] = [
            enemy for enemy in self.doc.get("enemies", [])
            if not enemy.pop("__detach_for_delete__", False)
        ]
        remaining_devices = [
            item.get("id") for item in self.doc.get("puzzle_devices", [])
            if isinstance(item, dict) and item.get("id") not in target_ids
        ]
        retained_fields = []
        for item in self.doc.get("movable_fields", []):
            if not isinstance(item, dict):
                continue
            if item.get("controller_id") in target_ids:
                if not remaining_devices:
                    continue
                item["controller_id"] = remaining_devices[0]
            if isinstance(item.get("object_ids"), list):
                item["object_ids"] = [value for value in item["object_ids"] if value not in target_ids]
                if not item["object_ids"]:
                    continue
            if isinstance(item.get("requires"), list):
                item["requires"] = [
                    requirement for requirement in item["requires"]
                    if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                ]
            retained_fields.append(item)
        self.doc["movable_fields"] = retained_fields
        for collection in ("current_zones", "puzzle_devices", "ecosystem_fields"):
            for item in self.doc.get(collection, []):
                if not isinstance(item, dict):
                    continue
                if item.get("source_id") in target_ids:
                    item["source_id"] = None
                if isinstance(item.get("requires"), list):
                    item["requires"] = [
                        requirement for requirement in item["requires"]
                        if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                    ]
        network = self.doc.get("light_network")
        if isinstance(network, dict):
            network["mirrors"] = [
                item for item in network.get("mirrors", [])
                if not isinstance(item, dict) or item.get("deviceId") not in target_ids
            ]
            network["receivers"] = [
                item for item in network.get("receivers", [])
                if not isinstance(item, dict) or item.get("id") not in target_ids
            ]
            network["obstacles"] = [
                item for item in network.get("obstacles", [])
                if not isinstance(item, dict) or item.get("object_id") not in target_ids
            ]
            network["prisms"] = [
                item for item in network.get("prisms", [])
                if not isinstance(item, dict) or item.get("id") not in target_ids
            ]
            network["sources"] = [
                item for item in network.get("sources", [])
                if not isinstance(item, dict) or item.get("id") not in target_ids
            ]
            for effect in network.get("effects", []):
                if not isinstance(effect, dict) or not isinstance(effect.get("when"), list):
                    continue
                effect["when"] = [
                    requirement for requirement in effect["when"]
                    if not isinstance(requirement, dict)
                    or requirement.get("id", requirement.get("device_id")) not in reference_ids
                ]
        predator_profile = self.doc.get("predator_prey", {})
        if isinstance(predator_profile, dict) and isinstance(predator_profile.get("puzzle_tags"), list):
            predator_profile["puzzle_tags"] = [
                tag for tag in predator_profile["puzzle_tags"]
                if not isinstance(tag, str) or tag not in target_ids
            ]
        objective = self.doc.get("objective", {})
        if isinstance(objective, dict):
            for field in ("steps", "required_states"):
                if isinstance(objective.get(field), list):
                    objective[field] = [
                        item for item in objective[field]
                        if not isinstance(item, dict) or item.get("id") not in target_ids
                    ]
        school = objective.get("school", {}) if isinstance(objective, dict) else {}
        if isinstance(school, dict):
            if isinstance(school.get("route"), list):
                school["route"] = [
                    item for item in school["route"]
                    if not isinstance(item, dict)
                    or (item.get("id") not in target_ids and item.get("device_id") not in target_ids)
                ]
            lure = school.get("lure")
            if isinstance(lure, dict) and lure.get("device_id") in target_ids:
                school.pop("lure", None)
            plate = school.get("plate")
            if isinstance(plate, dict) and (
                plate.get("device_id") in target_ids
                or plate.get("cache_device_id") in target_ids
            ):
                school.pop("plate", None)
            current = school.get("entity_current")
            if isinstance(current, dict) and current.get("device_id") in target_ids:
                # The current remains usable as an ungated field after its
                # optional controller is deleted.
                current["device_id"] = None
        diver_plates = objective.get("diver_plates", []) if isinstance(objective, dict) else []
        if isinstance(diver_plates, list):
            objective["diver_plates"] = [
                item for item in diver_plates
                if not isinstance(item, dict)
                or (item.get("id") not in target_ids and item.get("device_id") not in target_ids)
            ]
        duet = objective.get("duet", {}) if isinstance(objective, dict) else {}
        if isinstance(duet, dict) and any(
            duet.get(field) in target_ids
            for field in ("dawn_device", "dusk_device", "solo_switch_device", "cache_device")
        ):
            # A duet is a four-device contract. Do not retain a partially
            # configured duet after one of its required devices is deleted.
            objective.pop("duet", None)
        companion = objective.get("companion", {}) if isinstance(objective, dict) else {}
        companion_plates = companion.get("plates", []) if isinstance(companion, dict) else []
        if isinstance(companion_plates, list):
            companion["plates"] = [
                item for item in companion_plates
                if not isinstance(item, dict)
                or (item.get("id") not in target_ids and item.get("device_id") not in target_ids)
            ]
        task = companion.get("task", {}) if isinstance(companion, dict) else {}
        if isinstance(task, dict):
            if task.get("device_id") in target_ids:
                companion.pop("task", None)
            elif isinstance(task.get("prerequisites"), list):
                task["prerequisites"] = [
                    item for item in task["prerequisites"]
                    if not isinstance(item, dict) or item.get("id") not in target_ids
                ]

        runtime = self.doc.get("objective", {}).get("campaign_runtime", {})
        if isinstance(runtime, dict) and runtime.get("schema_version") == 1:
            for section in (
                "ordered_sequences", "rotating_fans", "deflectors", "frost_zones",
                "phased_currents", "pressure_pulses", "thermal_fields",
                "root_weights", "anchors",
            ):
                records = runtime.get(section, [])
                retained = []
                for record in records if isinstance(records, list) else []:
                    if not isinstance(record, dict):
                        continue
                    linked = {
                        str(record.get(field)) for field in (
                            "id", "device_id", "receiver_id", "object_id", "plate_id",
                        ) if record.get(field) is not None
                    }
                    if linked & target_ids:
                        continue
                    if record.get("requires_device_id") in target_ids:
                        record["requires_device_id"] = None
                    if isinstance(record.get("steps"), list):
                        record["steps"] = [
                            step for step in record["steps"]
                            if isinstance(step, str) and step not in target_ids
                        ]
                    for field in ("requires", "gate"):
                        if isinstance(record.get(field), list):
                            record[field] = [
                                entry for entry in record[field]
                                if not isinstance(entry, dict) or entry.get("id") not in target_ids
                            ]
                    if record.get("device_id") in target_ids:
                        record["device_id"] = None
                    retained.append(record)
                runtime[section] = retained
            runtime["mirror_requirements"] = [
                entry for entry in runtime.get("mirror_requirements", [])
                if not isinstance(entry, dict) or entry.get("id") not in target_ids
            ]
        if not preserve_selected:
            # Keep the helper's direct-use contract: detach dependants and
            # remove the referenced entities. The interactive delete path opts
            # out so it can remove its original selections by stable indices.
            self.doc["movable_objects"] = [
                item for item in self.doc.get("movable_objects", [])
                if not isinstance(item, dict) or item.get("id") not in target_ids
            ]
            self.doc["puzzle_devices"] = [
                item for item in self.doc.get("puzzle_devices", [])
                if not isinstance(item, dict) or item.get("id") not in target_ids
            ]

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        nested_keys = {
            "predator_prey_roster": "roster",
            "predator_prey_refuges": "refuges",
            "predator_prey_occluders": "occluders",
        }
        profile = self.doc.get("predator_prey", {})
        removable_nested = [
            (key, index) for key, index in targets
            if key in nested_keys and isinstance(profile, dict)
            and 0 <= index < len(profile.get(nested_keys[key], []))
        ]
        removable_surface_openings = [
            (key, index) for key, index in targets
            if key == "surface_openings"
            and 0 <= index < len(self.doc.get("surface_profile", {}).get("holes", []))
        ]
        removable_light = [(key, index) for key, index in targets
                           if key in {"light_sources", "light_mirrors", "light_receivers"}
                           and 0 <= index < len(self.doc.get("light_network", {}).get(
                               {"light_sources": "sources", "light_mirrors": "mirrors",
                                "light_receivers": "receivers"}[key], []))]
        removable_profile = [
            (key, index) for key, index in targets
            if (key in geometry.PROFILE_SINGLE_PATHS or key in geometry.PROFILE_ARRAY_PATHS
                or key in geometry.PROFILE_ZONE_KEYS)
            and geometry.profile_item(self.doc, key, index) is not None
        ]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        remove_station = ("boss_station", 0) in targets and isinstance(
            self.doc.get("objective", {}).get("boss_station"), dict
        )
        if not removable and not removable_nested and not removable_surface_openings and not removable_light and not removable_profile and not remove_boss and not remove_station:
            return
        target_ids = self._selected_reference_ids(targets)
        self.snapshot()
        if detach:
            self._detach_references(target_ids, preserve_selected=True)
        else:
            # Effects may depend on several puzzle-device states. Deleting a
            # device removes only its condition, retaining the useful effect
            # and any independent requirements.
            network = self.doc.get("light_network", {})
            if isinstance(network, dict):
                reference_ids = target_ids | {f"object:{item}" for item in target_ids}
                for effect in network.get("effects", []):
                    if isinstance(effect, dict) and isinstance(effect.get("when"), list):
                        effect["when"] = [
                            requirement for requirement in effect["when"]
                            if not isinstance(requirement, dict)
                            or requirement.get("id", requirement.get("device_id")) not in reference_ids
                        ]
        if remove_boss:
            self.doc["boss"] = None
        if remove_station:
            self.doc.setdefault("objective", {}).pop("boss_station", None)
        for key, index in sorted(removable_profile, key=lambda pair: (pair[0], pair[1]), reverse=True):
            self._remove_profile_canvas_object(key, index)
        removed_platforms = {self.doc.get(key, [])[index].get("id")
                             for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                self.doc.get(key, []).pop(index)
        holes = self.doc.get("surface_profile", {}).get("holes", [])
        for _, index in sorted(removable_surface_openings, key=lambda pair: pair[1], reverse=True):
            holes.pop(index)
        for key in {key for key, _ in removable_nested}:
            collection = nested_keys[key]
            items = self.doc.get("predator_prey", {}).get(collection, [])
            for _, index in sorted((item for item in removable_nested if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                removed = items.pop(index)
                if key == "predator_prey_roster":
                    self.doc["predator_prey"].get("recovery_targets", {}).pop(str(removed.get("id")), None)
        network = self.doc.get("light_network", {})
        removed_device_ids = set()
        for key, index in sorted(removable_light, key=lambda pair: (pair[0], pair[1]), reverse=True):
            section = {"light_sources": "sources", "light_mirrors": "mirrors",
                       "light_receivers": "receivers", "light_prisms": "prisms", "light_obstacles": "obstacles"}[key]
            item = network.get(section, []).pop(index)
            if key == "light_mirrors" and isinstance(item.get("deviceId"), str):
                removed_device_ids.add(item["deviceId"])
            elif key == "light_receivers" and isinstance(item.get("id"), str):
                removed_device_ids.add(item["id"])
        if removed_device_ids:
            self.doc["puzzle_devices"] = [
                device for device in self.doc.get("puzzle_devices", [])
                if device.get("id") not in removed_device_ids
            ]
        if removed_platforms and not detach:
            fallback = self._required_doc_value("platforms")[0]["id"] if self._required_doc_value("platforms") else ""
            for enemy in self.doc.get("enemies", []):
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable) + len(removable_nested) + len(removable_surface_openings) + len(removable_light) + len(removable_profile) + int(remove_boss) + int(remove_station)} object(s)" + (" and detached references" if detach else "")
        self.selected = None
        self.selected_items.clear()
        self.pending_delete_targets.clear()
        self.pending_delete_dependents.clear()
        self.dialog = ""

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        nested_keys = {
            "predator_prey_roster": "roster",
            "predator_prey_refuges": "refuges",
            "predator_prey_occluders": "occluders",
        }
        profile = self.doc.get("predator_prey", {})
        removable_nested = [
            (key, index) for key, index in targets
            if key in nested_keys and isinstance(profile, dict)
            and 0 <= index < len(profile.get(nested_keys[key], []))
        ]
        removable_surface_openings = [
            (key, index) for key, index in targets
            if key == "surface_openings"
            and 0 <= index < len(self.doc.get("surface_profile", {}).get("holes", []))
        ]
        removable_light = [(key, index) for key, index in targets
                           if key in {"light_sources", "light_mirrors", "light_receivers"}
                           and 0 <= index < len(self.doc.get("light_network", {}).get(
                               {"light_sources": "sources", "light_mirrors": "mirrors",
                                "light_receivers": "receivers"}[key], []))]
        removable_profile = [
            (key, index) for key, index in targets
            if (key in geometry.PROFILE_SINGLE_PATHS or key in geometry.PROFILE_ARRAY_PATHS
                or key in geometry.PROFILE_ZONE_KEYS)
            and geometry.profile_item(self.doc, key, index) is not None
        ]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        remove_station = ("boss_station", 0) in targets and isinstance(
            self.doc.get("objective", {}).get("boss_station"), dict
        )
        if not removable and not removable_nested and not removable_surface_openings and not removable_light and not removable_profile and not remove_boss and not remove_station:
            if self.selected:
                self.message = "Start and exit markers cannot be deleted; move or replace them"
            return
        target_ids = self._selected_reference_ids(targets)
        dependents = self._reference_dependents(target_ids)
        if dependents:
            self.pending_delete_targets = targets
            self.pending_delete_dependents = dependents
            self.dialog = "delete_references"
            self.dialog_text = "D detach references and delete · C cancel"
            self.message = "Referenced by: " + ", ".join(dependents[:6])
            return
        self._delete_selection_now(targets)

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        light_sections = {
            "light_sources": "sources", "light_mirrors": "mirrors",
            "light_receivers": "receivers", "light_prisms": "prisms", "light_obstacles": "obstacles",
        }
        for key, index in targets:
            if key in light_sections:
                network = self.doc.get("light_network", {})
                items = network.get(light_sections[key], []) if isinstance(network, dict) else []
                if not isinstance(items, list) or not 0 <= index < len(items):
                    continue
                payload = {"__editor_light_item__": copy.deepcopy(items[index])}
                if key in {"light_mirrors", "light_receivers"}:
                    reference = items[index].get("deviceId" if key == "light_mirrors" else "id")
                    device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                   if isinstance(entry, dict) and entry.get("id") == reference), None)
                    if device is not None:
                        payload["__editor_device__"] = copy.deepcopy(device)
                self.clipboard.append((key, payload))
            elif key == "boss_station":
                station = self.doc.get("objective", {}).get("boss_station")
                if index == 0 and isinstance(station, dict):
                    self.clipboard.append((key, copy.deepcopy(station)))
            elif key == "surface_openings":
                items = self.doc.get("surface_profile", {}).get("holes", [])
                if isinstance(items, list) and 0 <= index < len(items):
                    self.clipboard.append((key, copy.deepcopy(items[index])))
            elif key in {"predator_prey_roster", "predator_prey_refuges", "predator_prey_occluders"}:
                collection = {"predator_prey_roster": "roster", "predator_prey_refuges": "refuges", "predator_prey_occluders": "occluders"}[key]
                profile = self.doc.get("predator_prey", {})
                items = profile.get(collection, []) if isinstance(profile, dict) else []
                if isinstance(items, list) and 0 <= index < len(items):
                    self.clipboard.append((key, copy.deepcopy(items[index])))
            else:
                items = self.doc.get(key, [])
                if isinstance(items, list) and 0 <= index < len(items):
                    self.clipboard.append((key, copy.deepcopy(items[index])))
        if self.clipboard:
            self.message = f"Copied {len(self.clipboard)} object(s)"

    def paste_selection(self) -> None:
        if not self.clipboard:
            return
        self.snapshot()
        self.selected_items.clear()
        for key, original in self.clipboard:
            if key == "boss_station" and isinstance(original, dict):
                objective = self.doc.setdefault("objective", {})
                item = copy.deepcopy(original)
                item["x"] = float(item.get("x", 0)) + self.grid
                item["y"] = float(item.get("y", 0)) + self.grid
                if "id" in item:
                    item["id"] = self._unique_id("boss-station")
                objective["boss_station"] = item
                target = (key, 0)
            elif key in {"light_sources", "light_mirrors", "light_receivers", "light_prisms", "light_obstacles"} and isinstance(original, dict) and "__editor_light_item__" in original:
                section = {"light_sources": "sources", "light_mirrors": "mirrors",
                           "light_receivers": "receivers", "light_prisms": "prisms", "light_obstacles": "obstacles"}[key]
                network = self.doc.setdefault("light_network", {
                    "maxBounces": 0, "maxSegments": 64,
                    "sources": [], "mirrors": [], "receivers": [], "obstacles": [],
                })
                items = network.setdefault(section, [])
                item = copy.deepcopy(original["__editor_light_item__"])
                item["x"] = float(item.get("x", 0)) + self.grid
                item["y"] = float(item.get("y", 0)) + self.grid
                if key == "light_sources":
                    used = {str(entry.get("id")) for entry in items if isinstance(entry, dict)}
                    number = 1
                    while f"light-source-{number}" in used:
                        number += 1
                    item["id"] = f"light-source-{number}"
                elif key == "light_prisms":
                    item["id"] = self._unique_id("light-prism")
                elif key == "light_obstacles":
                    item["id"] = self._unique_id("light-obstacle")
                else:
                    devices = self.doc.setdefault("puzzle_devices", [])
                    used = {str(entry.get("id")) for entry in devices if isinstance(entry, dict)}
                    number = 1
                    while f"light-device-{number}" in used:
                        number += 1
                    device_id = f"light-device-{number}"
                    device = copy.deepcopy(original.get("__editor_device__"))
                    if not isinstance(device, dict):
                        device = {
                            "label": "Light mirror" if key == "light_mirrors" else "Light receiver",
                            "initial_state": False, "interaction_radius": 112,
                            "required": True, "transitions": [], "requires": [],
                        }
                    device["id"] = device_id
                    device["x"] = item["x"]
                    device["y"] = item["y"]
                    devices.append(device)
                    if key == "light_mirrors":
                        item["deviceId"] = device_id
                    else:
                        item["id"] = device_id
                items.append(item)
                target = (key, len(items) - 1)
            else:
                item = copy.deepcopy(original)
                centre = item.get("center")
                if key in {"movable_fields", "ecosystem_fields", "gravity_fields"} and isinstance(centre, (list, tuple)) and len(centre) == 2:
                    item["center"] = [float(centre[0]) + self.grid, float(centre[1]) + self.grid]
                else:
                    item["x"] = float(item.get("x", 0)) + self.grid
                    item["y"] = float(item.get("y", 0)) + self.grid
                if key == "surface_openings":
                    item["id"] = self._unique_id("opening")
                    holes = self.doc.setdefault("surface_profile", {"schema_version": 1, "waterline_y": 0.0, "holes": []}).setdefault("holes", [])
                    holes.append(item)
                    target = (key, len(holes) - 1)
                elif key in {"predator_prey_roster", "predator_prey_refuges", "predator_prey_occluders"}:
                    profile = self._ensure_predator_prey_profile()
                    collection = {"predator_prey_roster": "roster", "predator_prey_refuges": "refuges", "predator_prey_occluders": "occluders"}[key]
                    items = profile.setdefault(collection, [])
                    if key == "predator_prey_roster":
                        role = str(item.get("id", "prey")).split("-", 1)[0]
                        if role not in {"predator", "prey"}:
                            role = "prey"
                        used = {str(entry.get("id")) for entry in items if isinstance(entry, dict)}
                        number = 1
                        while f"{role}-{number}" in used:
                            number += 1
                        item["id"] = f"{role}-{number}"
                    else:
                        prefix = "refuge" if key == "predator_prey_refuges" else "hunt-occluder"
                        used = {str(entry.get("id")) for entry in items if isinstance(entry, dict)}
                        number = 1
                        while f"{prefix}-{number}" in used:
                            number += 1
                        item["id"] = f"{prefix}-{number}"
                    items.append(item)
                    target = (key, len(items) - 1)
                else:
                    if "id" in item:
                        prefix = {"platforms": "platform", "hazards": "hazard",
                                  "enemies": "enemy", "collectibles": "collectible"}.get(key, "item")
                        item["id"] = self._unique_id(prefix)
                    if key == "enemies" and self._required_doc_value("platforms"):
                        item["platform"] = min(self._required_doc_value("platforms"), key=lambda p: abs(p["x"] - item["x"]))["id"]
                    items = self.doc.setdefault(key, [])
                    items.append(item)
                    target = (key, len(items) - 1)
            self.selected = target
            self.selected_items.add(target)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        return self.model.unique_id(prefix)

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if key in {"light_sources", "light_mirrors", "light_receivers", "light_prisms", "light_obstacles"}:
                section = {"light_sources": "sources", "light_mirrors": "mirrors",
                           "light_receivers": "receivers", "light_prisms": "prisms", "light_obstacles": "obstacles"}[key]
                items = self.doc.get("light_network", {}).get(section, [])
                if 0 <= index < len(items):
                    items[index]["x"] = float(items[index].get("x", 0)) + dx
                    items[index]["y"] = float(items[index].get("y", 0)) + dy
                    if key not in {"light_sources", "light_obstacles"}:
                        ref_key = "deviceId" if key == "light_mirrors" else "id"
                        device_id = items[index].get(ref_key)
                        device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                       if entry.get("id") == device_id), None)
                        if device is not None:
                            device["x"], device["y"] = items[index]["x"], items[index]["y"]
            elif key == "surface_openings":
                holes = self.doc.get("surface_profile", {}).get("holes", [])
                if 0 <= index < len(holes):
                    holes[index]["x"] = float(holes[index].get("x", 0)) + dx
                    holes[index]["y"] = float(holes[index].get("y", 0)) + dy
            elif key in {"predator_prey_roster", "predator_prey_refuges"}:
                profile = self.doc.get("predator_prey", {})
                collection = "roster" if key == "predator_prey_roster" else "refuges"
                items = profile.get(collection, []) if isinstance(profile, dict) else []
                if 0 <= index < len(items):
                    items[index]["x"] = float(items[index].get("x", 0)) + dx
                    items[index]["y"] = float(items[index].get("y", 0)) + dy
            elif key in {"movable_fields", "ecosystem_fields", "gravity_fields"}:
                items = self.doc.get(key, [])
                if 0 <= index < len(items):
                    item = items[index]
                    centre = item.get("center")
                    if isinstance(centre, (list, tuple)) and len(centre) == 2:
                        item["center"] = [float(centre[0]) + dx, float(centre[1]) + dy]
                    else:
                        # Preserve legacy x/y-authored fields while moving
                        # centre-authored records through their actual anchor.
                        item["x"] = float(item.get("x", 0)) + dx
                        item["y"] = float(item.get("y", 0)) + dy
            elif key == "boss_station":
                station = self.doc.get("objective", {}).get("boss_station")
                if index == 0 and isinstance(station, dict):
                    station["x"] = float(station.get("x", 0)) + dx
                    station["y"] = float(station.get("y", 0)) + dy
            elif key in {
                "acoustic_chamber", "acoustic_console", "shade_plates",
                "companion_start", "companion_task", "breath_zone",
                "breath_pockets", "pressure_zone", "pressure_domes",
                "pressure_fields", "pressure_emitters", "pressure_relays", "water_volumes",
                "campaign_sequences", "campaign_fans", "campaign_deflectors",
                "campaign_frost_zones", "campaign_phased_currents",
                "campaign_pressure_pulses", "campaign_thermal_fields",
                "campaign_root_weights", "campaign_anchors", "light_prisms",
                "school_start", "school_route", "school_lure", "school_plate",
                "school_entity_current", "diver_plates", "companion_plates", "predator_prey_occluders", "duet_cache",
            }:
                self._translate_profile_canvas_object(key, index, dx, dy)
            elif isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                item = self.doc.get(key, [])[index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self._required_doc_value(key)["x"] += dx
                self._required_doc_value(key)["y"] += dy

    def cycle_selection(self, *, reverse: bool = False) -> None:
        objects = []
        seen: set[tuple[str, int]] = set()

        def include(key: str, index: int) -> None:
            token = (key, index)
            bounds = self.object_bounds(key, index)
            if bounds is not None and token not in seen:
                seen.add(token)
                objects.append((key, index, bounds.centerx))

        collection_keys = (
            "platforms", "hazards", "enemies", "collectibles", "decorations",
            "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
            "gravity_fields", "current_zones", "echo_surfaces", "kelp_fields",
            "moving_platforms",
        )
        for key in collection_keys:
            for index in range(len(self.doc.get(key, []))):
                include(key, index)

        for index in range(len(self.doc.get("surface_profile", {}).get("holes", []))):
            include("surface_openings", index)

        profile = self.doc.get("predator_prey", {})
        if isinstance(profile, dict):
            for key, section in (
                ("predator_prey_roster", "roster"),
                ("predator_prey_refuges", "refuges"),
                ("predator_prey_occluders", "occluders"),
            ):
                for index in range(len(profile.get(section, []))):
                    include(key, index)

        network = self.doc.get("light_network", {})
        if isinstance(network, dict):
            for key, section in (
                ("light_sources", "sources"),
                ("light_mirrors", "mirrors"),
                ("light_receivers", "receivers"),
                ("light_prisms", "prisms"),
                ("light_obstacles", "obstacles"),
            ):
                for index in range(len(network.get(section, []))):
                    include(key, index)

        for key in (*geometry.PROFILE_SINGLE_PATHS.keys(), *geometry.PROFILE_ARRAY_PATHS.keys(),
                    *geometry.PROFILE_ZONE_KEYS.keys()):
            for index in range(len(geometry.profile_collection(self.doc, key))):
                include(key, index)

        authored = self.doc.get("authored_puzzle", {})
        if isinstance(authored, dict):
            for index in range(len(authored.get("devices", []))):
                include("authored_puzzle_devices", index)

        for key in ("boss", "boss_station"):
            if key == "boss_station":
                present = isinstance(self.doc.get("objective", {}).get(key), dict)
            else:
                present = isinstance(self.doc.get(key), dict) and (
                    key != "boss" or self.doc.get(key) is not None
                )
            if present:
                include(key, 0)

        # Keyboard traversal follows world-space horizontal order, including
        # the fixed start/exit anchors so keyboard users can reach them too.
        for key in ("start", "exit"):
            if isinstance(self.doc.get(key), dict):
                include(key, 0)

        objects.sort(key=lambda item: (item[2], 0 if item[0] in {"start", "exit"} else 1, item[0], item[1]))
        if not objects:
            self.selected = None
            self.selected_items.clear()
            return
        current = next((i for i, item in enumerate(objects)
                        if self.selected == (item[0], item[1])), -1)
        if current < 0:
            # With no current selection, forward starts at the first item and
            # reverse starts at the last item.
            current = len(objects) if reverse else -1
        current = (current + (-1 if reverse else 1)) % len(objects)
        self.selected = objects[current][:2]
        self.selected_items = {self.selected}

    def _ensure_predator_prey_profile(self) -> dict:
        profile = self.doc.setdefault("predator_prey", {
            "schema_version": 1,
            "bounds": [0.0, 0.0, float(self.doc.get("width", 4800)), float(self.doc.get("height", 840))],
            "species": [],
            "relationships": [],
            "roster": [],
            "refuges": [],
            "occluders": [],
            "puzzle_tags": [],
            "recovery_targets": {},
            "recovery_speed": 90.0,
        })
        species = profile.setdefault("species", [])
        defaults = (
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ["hunts"], "perception_radius": 320.0,
                "preferred_distance": 0.0, "cruise_speed": 82.0,
                "pursuit_speed": 150.0, "escape_speed": 0.0,
                "turn_rate": 4.0, "capture_radius": 20.0,
                "cooldown_seconds": 2.0, "field_response_tags": [],
            },
            {
                "species_id": "reef-minnow", "ecosystem_role": "prey",
                "behavior_tags": ["evades", "schooling", "refuge_seeking"],
                "perception_radius": 260.0, "preferred_distance": 80.0, "group_id": "reef-school",
                "cruise_speed": 88.0, "pursuit_speed": 0.0,
                "escape_speed": 142.0, "turn_rate": 5.0,
                "capture_radius": 0.0, "cooldown_seconds": 0.0,
                "field_response_tags": ["attractible", "repellible"],
            },
        )
        for definition in defaults:
            if not any(item.get("species_id") == definition["species_id"] for item in species):
                species.append(dict(definition))
        relationships = profile.setdefault("relationships", [])
        if not any(item.get("id") == "reef-hunter-minnow" for item in relationships):
            relationships.append({
                "id": "reef-hunter-minnow",
                "predator_species": "reef-hunter",
                "prey_species": "reef-minnow",
                "outcome": "scatter",
                "prey_recovery": "respawn_at_origin",
            })
        return profile

    def _ensure_acoustic_memory_profile(self) -> dict:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        memory = objective.setdefault("acoustic_memory", {})
        devices = self.doc.get("puzzle_devices", [])
        surfaces = self.doc.get("echo_surfaces", [])
        memory.setdefault("id", "custom-acoustic-memory")
        memory.setdefault("bounds", {"x": 0.0, "y": 0.0, "w": 360.0, "h": 240.0})
        memory.setdefault("console", {"x": 180.0, "y": 120.0, "radius": 48.0})
        memory.setdefault("max_pulses", 4)
        memory.setdefault("max_echoes_per_pulse", 12)
        memory.setdefault("replay_interval_seconds", 0.65)
        memory.setdefault("reveal_duration_seconds", 9.0)
        memory.setdefault("min_origin_separation", 220.0)
        memory.setdefault("min_pulses", 2)
        memory.setdefault("reveal_device_id", str(devices[0].get("id", "")) if devices else "")
        memory.setdefault("required_surface_ids", [
            str(item.get("id")) for item in surfaces[:2] if isinstance(item, dict) and item.get("id")
        ])
        return memory

    def _ensure_shade_profile(self) -> dict:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        shade = objective.setdefault("shade", {})
        shade.setdefault("interactions", [])
        shade.setdefault("plates", [])
        return shade

    def _ensure_companion_profile(self, x: float = 160.0, y: float = 160.0) -> dict:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        companion = objective.setdefault("companion", {})
        companion.setdefault("enabled", True)
        companion.setdefault("name", "Companion")
        companion.setdefault("recover_to_start", True)
        companion.setdefault("recover_during_assist", True)
        companion.setdefault("start", {"x": float(x), "y": float(y)})
        companion.setdefault("bounds", [
            0.0, float(self.doc.get("width", 4800)),
            0.0, float(self.doc.get("height", 840)),
        ])
        companion.setdefault("command_radius", 118.0)
        companion.setdefault("speed", 195.0)
        companion.setdefault("follow_distance", 98.0)
        companion.setdefault("recover_distance", 1500.0)
        companion.setdefault("task_range", 48.0)
        companion.setdefault("task", {})
        return companion

    def _ensure_school_profile(self, x: float = 430.0, y: float = 320.0) -> dict:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        school = objective.setdefault("school", {})
        school.setdefault("id", self._unique_id("school"))
        school.setdefault("start", {"x": float(x), "y": float(y)})
        school.setdefault("route", [])
        school.setdefault("bounds", [
            0.0, 0.0, float(self.doc.get("width", 4800)),
            float(self.doc.get("height", 840)),
        ])
        school.setdefault("speed", 145.0)
        school.setdefault("scatter_speed", 92.0)
        school.setdefault("scatter_seconds", 1.5)
        school.setdefault("reform_seconds", 1.0)
        school.setdefault("member_count", 5)
        school.setdefault("member_offsets", [-18.0, -9.0, 0.0, 9.0, 18.0])
        school.setdefault("call_radius", 900.0)
        school.setdefault("follow_seconds", 8.0)
        school.setdefault("field_tags", [])
        return school

    def _ensure_duet_profile(self, x: float, y: float) -> dict:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        duet = objective.setdefault("duet", {"min_players": 2})
        duet.setdefault("min_players", 2)
        duet.setdefault("dawn_device", "")
        duet.setdefault("dusk_device", "")
        duet.setdefault("solo_switch_device", self._ensure_campaign_device(
            "sanctum-solo-switch", "Sanctum solo release", x + 180.0, y,
        ))
        duet.setdefault("cache_device", self._ensure_campaign_device(
            "sanctum-duet-cache", "Sanctum duet cache", x + 250.0, y,
        ))
        return duet

    def _place_school_object(self, tool: str, x: float, y: float,
                             width: float | None = None, height: float | None = None) -> bool:
        # When a profile is first created by placing a route, lure, plate or
        # current, keep the implicit start marker away from that same point so
        # the newly placed object remains independently selectable.
        start_x = x if tool == "school_start" else max(0.0, x - 160.0)
        start_y = y if tool == "school_start" else max(0.0, y - 80.0)
        school = self._ensure_school_profile(start_x, start_y)
        if tool == "school_start":
            school["start"] = {"x": float(x), "y": float(y)}
            self.selected = ("school_start", 0)
        elif tool == "school_waypoint":
            route = school.setdefault("route", [])
            device_id = self._ensure_campaign_device(
                self._unique_id("school-waypoint-device"),
                f"School route {len(route) + 1}", x, y,
            )
            route.append({
                "id": self._unique_id("school-waypoint"),
                "x": float(x), "y": float(y),
                "device_id": device_id, "state": True,
            })
            self.selected = ("school_route", len(route) - 1)
        elif tool == "school_lure":
            device_id = self._ensure_campaign_device(
                self._unique_id("school-lure-device"), "Glowfish school lure", x, y,
            )
            school["lure"] = {
                "device_id": device_id, "x": float(x), "y": float(y),
                "radius": 1050.0, "arrival_radius": 42.0,
            }
            self.selected = ("school_lure", 0)
        elif tool == "school_plate":
            plate_device = self._ensure_campaign_device(
                "garden-ecosystem-plate", "Glowfish school pressure plate", x, y,
            )
            cache_device = self._ensure_campaign_device(
                "garden-ecosystem-cache", "Glowfish garden cache", x + 170.0, y,
            )
            school["plate"] = {
                "device_id": plate_device, "cache_device_id": cache_device,
                "x": float(x), "y": float(y), "radius": 58.0,
                "hold_seconds": 0.5,
            }
            self.selected = ("school_plate", 0)
        elif tool == "school_entity_current":
            left = float(x) - float(width or 180.0) / 2.0
            top = float(y) - float(height or 100.0) / 2.0
            device_id = self._ensure_campaign_device(
                self._unique_id("school-current-device"), "School current valve",
                float(x), float(y),
            )
            school["entity_current"] = {
                "x": left, "y": top,
                "w": max(float(self.grid), float(width or 180.0)),
                "h": max(float(self.grid), float(height or 100.0)),
                "flow_x": 80.0, "flow_y": 0.0,
                "device_id": device_id, "device_value": True,
                "max_speed": 260.0, "exclusions": [], "members": [],
            }
            self.selected = ("school_entity_current", 0)
        else:
            return False
        return True

    def _place_diver_plate(self, x: float, y: float,
                           width: float = 110.0, height: float = 54.0,
                           *, role: str = "Diver plate", actor_index: int | None = None) -> bool:
        plates = self.doc.setdefault("objective", {}).setdefault("diver_plates", [])
        left = max(0.0, min(
            float(self.doc.get("width", 4800)) - width, float(x) - width / 2,
        ))
        top = max(0.0, min(
            float(self.doc.get("height", 840)) - height, float(y) - height / 2,
        ))
        device_id = self._ensure_campaign_device(
            self._unique_id("diver-plate-device"), f"{role} pressure plate", x, y,
        )
        plates.append({
            "id": self._unique_id("diver-plate"),
            "role": role, "device_id": device_id,
            "x": left, "y": top, "w": width, "h": height,
            "actor_index": actor_index, "center_test": True,
            "active_state": True, "inactive_state": False,
            "required_dwell_seconds": 0.0,
        })
        self.selected = ("diver_plates", len(plates) - 1)
        return True

    def _place_companion_plate(self, x: float, y: float,
                               width: float = 110.0, height: float = 54.0) -> bool:
        """Place a companion-triggered occupancy plate linked to a puzzle device."""
        world_width = float(self.doc.get("width", 4800))
        world_height = float(self.doc.get("height", 840))
        start_x = max(0.0, min(world_width, float(x) - 160.0))
        start_y = max(0.0, min(world_height, float(y) - 80.0))
        companion = self._ensure_companion_profile(start_x, start_y)
        plates = companion.setdefault("plates", [])
        width = max(float(self.grid), float(width))
        height = max(float(self.grid), float(height))
        world_width = float(self.doc.get("width", 4800))
        world_height = float(self.doc.get("height", 840))
        left = max(0.0, min(max(0.0, world_width - width), float(x) - width / 2.0))
        top = max(0.0, min(max(0.0, world_height - height), float(y) - height / 2.0))
        device_id = self._ensure_campaign_device(
            self._unique_id("companion-plate-device"), "Companion pressure plate",
            left + width / 2.0, top + height / 2.0,
        )
        plates.append({
            "id": self._unique_id("companion-plate"),
            "device_id": device_id,
            "x": left, "y": top, "w": width, "h": height,
            "active_state": True, "inactive_state": False,
        })
        self.selected = ("companion_plates", len(plates) - 1)
        return True

    def _place_duet_role(self, x: float, y: float) -> bool:
        duet = self._ensure_duet_profile(x, y)
        if not duet.get("dawn_device"):
            role, field, actor_index = "Dawn", "dawn_device", 0
        elif not duet.get("dusk_device"):
            role, field, actor_index = "Dusk", "dusk_device", 1
        else:
            role, field, actor_index = "Cache", "cache_device", None
        if role == "Cache":
            marker = {"x": float(x), "y": float(y)}
            duet["cache_marker"] = marker
            cache_id = self._ensure_campaign_device(
                "sanctum-duet-cache", "Sanctum duet cache", x, y,
            )
            cache_device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                 if isinstance(entry, dict) and entry.get("id") == cache_id), None)
            if cache_device is not None:
                cache_device["x"], cache_device["y"] = float(x), float(y)
            duet[field] = cache_id
            self.selected = ("duet_cache", 0)
            return True
        plates = self.doc.setdefault("objective", {}).setdefault("diver_plates", [])
        plate_count = sum(1 for item in plates if isinstance(item, dict) and item.get("role") in {"Dawn", "Dusk"})
        width, height = 110.0, 54.0
        left = max(0.0, min(float(self.doc.get("width", 4800)) - width, x - width / 2))
        top = max(0.0, min(float(self.doc.get("height", 840)) - height, y - height / 2))
        preferred = f"sanctum-{role.lower()}-role"
        device_id = self._ensure_campaign_device(preferred, f"Sanctum {role.lower()} role", x, y)
        duet[field] = device_id
        plates.append({
            "id": self._unique_id(f"duet-{role.lower()}-plate"),
            "role": role, "device_id": device_id,
            "x": left, "y": top, "w": width, "h": height,
            "actor_index": actor_index, "center_test": True,
            "active_state": True, "inactive_state": False,
            "required_dwell_seconds": 0.0,
        })
        self.selected = ("diver_plates", len(plates) - 1)
        return True

    def _ensure_breath_profile(self) -> dict:
        profile = self.doc.setdefault("breath_profile", {})
        profile.setdefault("zone", [
            0.0, 0.0, float(self.doc.get("width", 4800)),
            float(self.doc.get("height", 840)),
        ])
        profile.setdefault("pockets", [])
        profile.setdefault("max_air", 100.0)
        profile.setdefault("drain_per_second", 4.0)
        profile.setdefault("refill_per_second", 40.0)
        profile.setdefault("warning_at", 30.0)
        profile.setdefault("grace_seconds", 5.0)
        profile.setdefault("damage_interval_seconds", 2.5)
        return profile

    def _ensure_pressure_profile(self) -> dict:
        profile = self.doc.setdefault("pressure_profile", {})
        profile.setdefault("zone", [
            0.0, 0.0, float(self.doc.get("width", 4800)),
            float(self.doc.get("height", 840)),
        ])
        profile.setdefault("domes", [])
        profile.setdefault("fields", [])
        profile.setdefault("emitters", [])
        profile.setdefault("relays", [])
        profile.setdefault("water_volumes", [])
        profile.setdefault("max_exposure", 100.0)
        profile.setdefault("exposure_per_second", 16.0)
        profile.setdefault("recovery_per_second", 32.0)
        profile.setdefault("warning_at", 60.0)
        profile.setdefault("grace_seconds", 3.0)
        profile.setdefault("damage_interval_seconds", 2.0)
        return profile

    def _profile_collection(self, key: str) -> list[dict]:
        path = geometry.PROFILE_ARRAY_PATHS.get(key)
        if path is None:
            return []
        parent = self.doc
        for part in path[:-1]:
            if not isinstance(parent, dict):
                return []
            parent = parent.setdefault(part, {}) if part not in parent else parent[part]
        if not isinstance(parent, dict):
            return []
        return parent.setdefault(path[-1], [])

    def _translate_profile_canvas_object(self, key: str, index: int, dx: float, dy: float) -> bool:
        if key in geometry.PROFILE_ZONE_KEYS:
            profile = self.doc.get(geometry.PROFILE_ZONE_KEYS[key], {})
            zone = profile.get("zone") if isinstance(profile, dict) else None
            if not isinstance(zone, list) or len(zone) != 4:
                return False
            zone[0], zone[1] = float(zone[0]) + dx, float(zone[1]) + dy
            return True
        item = geometry.profile_item(self.doc, key, index)
        if item is None or "x" not in item or "y" not in item:
            return False
        item["x"] = float(item["x"]) + dx
        item["y"] = float(item["y"]) + dy
        if key in {"campaign_root_weights", "campaign_anchors"}:
            for field in ("start_x", "target_x", "plate_x", "min_x", "max_x"):
                if field in item:
                    item[field] = float(item[field]) + dx
            for field in ("start_y", "target_y", "plate_y", "min_y", "max_y"):
                if field in item:
                    item[field] = float(item[field]) + dy
            object_id = str(item.get("object_id", ""))
            movable = next((entry for entry in self.doc.get("movable_objects", [])
                            if isinstance(entry, dict) and entry.get("id") == object_id), None)
            if movable is not None:
                movable["x"] = float(movable.get("x", 0)) + dx
                movable["y"] = float(movable.get("y", 0)) + dy
                bounds = movable.get("bounds", [])
                if isinstance(bounds, list) and len(bounds) == 4:
                    movable["bounds"] = [float(bounds[0]) + dx, float(bounds[1]) + dx,
                                         float(bounds[2]) + dy, float(bounds[3]) + dy]
                movable["stops"] = [[float(stop[0]) + dx, float(stop[1]) + dy]
                                    for stop in movable.get("stops", [])
                                    if isinstance(stop, (list, tuple)) and len(stop) == 2]
            for field in self.doc.get("movable_fields", []):
                if isinstance(field, dict) and object_id in field.get("object_ids", []):
                    field["x"] = float(field.get("x", 0)) + dx
                    field["y"] = float(field.get("y", 0)) + dy
            plate_id = item.get("plate_id")
            plate = next((entry for entry in self.doc.get("puzzle_devices", [])
                          if isinstance(entry, dict) and entry.get("id") == plate_id), None)
            if plate is not None:
                plate["x"] = float(plate.get("x", 0)) + dx
                plate["y"] = float(plate.get("y", 0)) + dy
        elif key in {"campaign_fans", "campaign_deflectors"}:
            device_id = item.get("device_id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"], device["y"] = item["x"], item["y"]
            if key == "campaign_deflectors":
                mirror = next((entry for entry in self.doc.get("light_network", {}).get("mirrors", [])
                               if isinstance(entry, dict) and entry.get("deviceId") == device_id), None)
                if mirror is not None:
                    mirror["x"], mirror["y"] = item["x"], item["y"]
        elif key in {"school_route", "school_lure"}:
            device_id = item.get("device_id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"], device["y"] = item["x"], item["y"]
        elif key == "school_plate":
            device_id = item.get("device_id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"], device["y"] = item["x"], item["y"]
            cache_id = item.get("cache_device_id")
            cache_device = next((entry for entry in self.doc.get("puzzle_devices", [])
                                 if isinstance(entry, dict) and entry.get("id") == cache_id), None)
            if cache_device is not None:
                cache_device["x"] = float(item["x"]) + 170.0
                cache_device["y"] = float(item["y"])
        elif key == "school_entity_current":
            device_id = item.get("device_id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"] = float(item["x"]) + float(item.get("w", 0.0)) / 2.0
                device["y"] = float(item["y"]) + float(item.get("h", 0.0)) / 2.0
        elif key in {"diver_plates", "companion_plates"}:
            device_id = item.get("device_id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"] = float(item["x"]) + float(item.get("w", 0.0)) / 2.0
                device["y"] = float(item["y"]) + float(item.get("h", 0.0)) / 2.0
        elif key == "duet_cache":
            device_id = self.doc.get("objective", {}).get("duet", {}).get("cache_device")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == device_id), None)
            if device is not None:
                device["x"], device["y"] = item["x"], item["y"]
        return True

    def _remove_profile_canvas_object(self, key: str, index: int) -> bool:
        if key in geometry.PROFILE_ARRAY_PATHS:
            items = self._profile_collection(key)
            if 0 <= index < len(items):
                items.pop(index)
                return True
        if index != 0:
            return False
        if key in geometry.PROFILE_SINGLE_PATHS:
            path = geometry.PROFILE_SINGLE_PATHS[key]
            parent = self.doc
            for part in path[:-1]:
                if not isinstance(parent, dict) or not isinstance(parent.get(part), dict):
                    return False
                parent = parent[part]
            return parent.pop(path[-1], None) is not None
        if key in geometry.PROFILE_ZONE_KEYS:
            profile = self.doc.get(geometry.PROFILE_ZONE_KEYS[key], {})
            return isinstance(profile, dict) and profile.pop("zone", None) is not None
        return False

    def _ensure_campaign_runtime(self, kind: str) -> dict | None:
        objective = self.doc.setdefault("objective", {"type": "reach_exit"})
        runtime = objective.setdefault("campaign_runtime", {})
        if not isinstance(runtime, dict):
            self.message = "Campaign runtime data must be an object"
            return None
        existing_kind = runtime.get("kind")
        if existing_kind not in (None, "", kind, "custom_campaign"):
            self.message = f"This level already uses the {existing_kind} campaign runtime"
            return None
        runtime["schema_version"] = 1
        runtime["kind"] = kind
        for section in (
            "ordered_sequences", "rotating_fans", "deflectors", "frost_zones",
            "phased_currents", "pressure_pulses", "thermal_fields",
            "root_weights", "anchors", "mirror_requirements",
        ):
            values = runtime.setdefault(section, [])
            if not isinstance(values, list):
                self.message = f"Campaign runtime section {section} must be an array"
                return None
        return runtime

    def _ensure_campaign_device(
        self, preferred_id: str, label: str, x: float, y: float,
        *, state_cycle: int = 0, initial_state: bool | int = False,
    ) -> str:
        devices = self.doc.setdefault("puzzle_devices", [])
        existing = next((item for item in devices if isinstance(item, dict)
                         and item.get("id") == preferred_id), None)
        if existing is not None:
            return preferred_id
        device_id = preferred_id if not any(
            isinstance(item, dict) and item.get("id") == preferred_id for item in devices
        ) else self._unique_id(preferred_id)
        record = {
            "id": device_id, "label": label, "x": float(x), "y": float(y),
            "initial_state": initial_state, "required": True,
            "interaction_radius": 112.0, "requires": [], "transitions": [],
        }
        if state_cycle:
            record["state_cycle"] = int(state_cycle)
        devices.append(record)
        return device_id

    def _place_campaign_runtime_tool(
        self, tool: str, x: float, y: float, width: float | None = None,
        height: float | None = None,
    ) -> bool:
        """Create a typed campaign-runtime record and all required runtime links."""
        x, y = float(x), float(y)
        left = x if width is not None else x - 60.0
        top = y if height is not None else y - 38.0
        w = max(float(self.grid), float(width if width is not None else 120.0))
        h = max(float(self.grid), float(height if height is not None else 76.0))
        if tool == "campaign_sequence":
            objective = self.doc.setdefault("objective", {"type": "reach_exit"})
            current = objective.get("campaign_runtime")
            kind = current.get("kind") if isinstance(current, dict) else None
            if kind not in {"spore_garden_sequence", "kelp_cathedral_sequence", "aurora_vault"}:
                kind = "spore_garden_sequence"
            runtime = self._ensure_campaign_runtime(kind)
            if runtime is None:
                return False
            sequence_ids = {
                "spore_garden_sequence": "spore-bells",
                "kelp_cathedral_sequence": "root-pillars",
                "aurora_vault": "aurora-beacons",
            }
            sequence_id = self._unique_id("campaign-sequence")
            preferred = sequence_ids[kind]
            if not any(item.get("id") == preferred for item in runtime["ordered_sequences"] if isinstance(item, dict)):
                sequence_id = preferred
            devices = self.doc.setdefault("puzzle_devices", [])
            if not devices:
                step_id = self._ensure_campaign_device(
                    self._unique_id("sequence-step"), "Sequence step", x, y,
                )
            else:
                step_id = str(min(devices, key=lambda item: math.hypot(
                    float(item.get("x", 0.0)) - x, float(item.get("y", 0.0)) - y,
                )).get("id"))
            record = {
                "id": sequence_id, "steps": [step_id],
                "requires_device_id": None, "requires_state": True,
                "x": left, "y": top, "w": w, "h": h,
            }
            runtime["ordered_sequences"].append(record)
            self.selected = ("campaign_sequences", len(runtime["ordered_sequences"]) - 1)
        elif tool == "campaign_fan":
            runtime = self._ensure_campaign_runtime("spore_garden_sequence")
            if runtime is None: return False
            device_id = self._ensure_campaign_device(
                "crosswind-fan", "Rotating current fan", x, y,
                state_cycle=4, initial_state=1,
            )
            teal_id = self._ensure_campaign_device(
                "teal-spore-bell", "Teal spore bell", x - 180.0, y + 100.0,
            )
            runtime["rotating_fans"].append({
                "id": self._unique_id("campaign-fan"), "device_id": device_id,
                "x": x, "y": y, "orientation": 1, "orientation_cycle": 4,
                "range": 560.0, "half_angle": 0.55,
                "current_zone_id": self._unique_id("campaign-fan-current"),
            })
            if not any(item.get("id") == "spore-bells" for item in runtime["ordered_sequences"] if isinstance(item, dict)):
                runtime["ordered_sequences"].append({
                    "id": "spore-bells", "steps": [teal_id],
                    "x": left, "y": top, "w": w, "h": h,
                })
            self.selected = ("campaign_fans", len(runtime["rotating_fans"]) - 1)
        elif tool == "campaign_deflector":
            runtime = self._ensure_campaign_runtime("kelp_cathedral_sequence")
            if runtime is None: return False
            device_id = self._ensure_campaign_device(
                "tide-deflector", "Tide deflector", x, y,
                state_cycle=4, initial_state=1,
            )
            valve_id = self._ensure_campaign_device(
                "tide-valve", "Tide valve", x - 180.0, y,
            )
            receiver_id = self._ensure_campaign_device(
                "tide-receiver", "Tide light receiver", x + 340.0, y,
            )
            runtime["deflectors"].append({
                "id": self._unique_id("campaign-deflector"), "device_id": device_id,
                "x": x, "y": y, "radius": 28.0,
                "orientation": 1, "orientation_cycle": 4,
                "requires_device_id": valve_id, "receiver_id": receiver_id,
            })
            if not any(item.get("id") == "root-pillars" for item in runtime["ordered_sequences"] if isinstance(item, dict)):
                runtime["ordered_sequences"].append({
                    "id": "root-pillars", "steps": [receiver_id],
                    "requires": {"id": receiver_id, "state": True},
                    "x": left, "y": top, "w": w, "h": h,
                })
            network = self.doc.setdefault("light_network", {
                "maxBounces": 4, "maxSegments": 32, "sources": [],
                "mirrors": [], "prisms": [], "receivers": [], "obstacles": [],
            })
            network.setdefault("sources", [])
            network.setdefault("mirrors", [])
            network.setdefault("prisms", [])
            network.setdefault("receivers", [])
            network.setdefault("obstacles", [])
            network["sources"].append({
                "id": self._unique_id("deflector-source"),
                "x": x - 320.0, "y": y - 95.0,
                "direction": [320.0, 95.0], "maxDistance": 1800.0,
                "color": "#a7f2ce", "requires": [{"id": valve_id, "state": True}],
            })
            network["mirrors"].append({
                "deviceId": device_id, "x": x, "y": y, "radius": 28.0,
                "normals": [[0.994, 0.114], [-0.114, 0.994],
                            [-0.994, -0.114], [0.114, -0.994]],
            })
            network["receivers"].append({
                "id": receiver_id, "x": x + 340.0, "y": y, "radius": 28.0,
            })
            self.selected = ("campaign_deflectors", len(runtime["deflectors"]) - 1)
        elif tool == "campaign_frost_zone":
            runtime = self._ensure_campaign_runtime("aurora_vault")
            if runtime is None: return False
            runtime["frost_zones"].append({
                "id": self._unique_id("campaign-frost"), "x": left, "y": top,
                "w": w, "h": h, "max_exposure_seconds": 9.0,
                "recovery_seconds": 5.0, "damage_interval_seconds": 2.5,
                "temperature": -42.0, "control_activate_at": -30.0,
                "control_release_at": -20.0,
            })
            self.selected = ("campaign_frost_zones", len(runtime["frost_zones"]) - 1)
        elif tool == "campaign_phased_current":
            runtime = self._ensure_campaign_runtime("smoker_fields")
            if runtime is None: return False
            runtime["phased_currents"].append({
                "id": self._unique_id("campaign-current"), "x": left, "y": top,
                "w": w, "h": h, "vx": 90.0, "vy": 0.0,
                "phase_period_seconds": 4.2, "phase_active_seconds": 1.8,
                "phase_gated": True, "device_id": None, "device_value": True,
            })
            self.selected = ("campaign_phased_currents", len(runtime["phased_currents"]) - 1)
        elif tool == "campaign_thermal_field":
            runtime = self._ensure_campaign_runtime("smoker_fields")
            if runtime is None: return False
            runtime["thermal_fields"].append({
                "id": self._unique_id("campaign-thermal"), "x": left, "y": top,
                "w": w, "h": h, "warning_seconds": 7.0,
                "recovery_seconds": 4.5, "phase_gated": True,
                "device_id": None, "device_value": True,
            })
            self.selected = ("campaign_thermal_fields", len(runtime["thermal_fields"]) - 1)
        elif tool == "campaign_pressure_pulse":
            runtime = self._ensure_campaign_runtime("smoker_fields")
            if runtime is None: return False
            device_id = self._ensure_campaign_device(
                "smoker-burst-valve", "Smoker pressure burst valve", x, y,
                initial_state=False,
            )
            runtime["pressure_pulses"].append({
                "id": self._unique_id("campaign-pressure-pulse"),
                "x": x, "y": y, "range": 720.0, "half_angle": 0.42,
                "impulse": 320.0, "warning_seconds": 0.35,
                "cooldown_seconds": 1.8, "pulse_seconds": 0.26,
                "device_id": device_id,
            })
            self.selected = ("campaign_pressure_pulses", len(runtime["pressure_pulses"]) - 1)
        elif tool == "campaign_root_weight":
            runtime = self._ensure_campaign_runtime("world_tree_roots")
            if runtime is None: return False
            used_positions = {str(item.get("position_key")) for item in runtime["root_weights"] if isinstance(item, dict)}
            position_key = "west" if "west" not in used_positions else "east" if "east" not in used_positions else ""
            if not position_key:
                self.message = "A World Tree campaign supports one west and one east root weight"
                return False
            controller_id = self._ensure_campaign_device(
                "root-current-valve", "Root current valve", x - 100.0, y,
                initial_state=False,
            )
            object_id = self._unique_id(f"{position_key}-root-weight-object")
            plate_id = self._ensure_campaign_device(
                f"{position_key}-root-plate", f"{position_key.title()} root cradle",
                x + 240.0, y,
            )
            target_x = x + 220.0
            bounds = [max(0.0, x - 280.0), min(float(self.doc.get("width", 4800)) - 26.0, x + 360.0),
                      max(0.0, y - 120.0), min(float(self.doc.get("height", 840)) - 21.0, y + 120.0)]
            self.doc.setdefault("movable_objects", []).append({
                "id": object_id, "x": x, "y": y, "w": 52.0, "h": 42.0,
                "bounds": bounds, "stops": [[x, y], [target_x, y]],
                "snap_radius": 34.0, "field_response_tags": ["attractible", "repellible"],
                "requires": [{"id": controller_id, "state": True}],
            })
            self.doc.setdefault("movable_fields", []).append({
                "id": self._unique_id("root-weight-field"), "controller_id": controller_id,
                "x": x, "y": y, "radius": 280.0, "strength": 220.0,
                "object_ids": [object_id], "stop_radius": 18.0,
                "requires": [{"id": controller_id, "state": True}],
            })
            runtime["root_weights"].append({
                "id": self._unique_id(f"{position_key}-root-weight"),
                "position_key": position_key, "object_id": object_id, "plate_id": plate_id,
                "x": x - 26.0, "y": y - 21.0, "w": 52.0, "h": 42.0,
                "start_x": x, "start_y": y, "target_x": target_x, "target_y": y,
                "min_x": bounds[0], "max_x": bounds[1],
                "min_y": bounds[2], "max_y": bounds[3],
                "plate_x": target_x - 48.0, "plate_y": y - 24.0,
                "plate_w": 96.0, "plate_h": 48.0,
                "target_stop": 1, "snap_radius": 34.0,
                "movement_speed": 220.0,
                "gate": [{"id": controller_id, "state": True}],
            })
            if not runtime["mirror_requirements"]:
                mirror_id = self._ensure_campaign_device(
                    "world-tree-mirror", "World Tree mirror", x + 420.0, y,
                    state_cycle=4, initial_state=0,
                )
                runtime["mirror_requirements"].append({"id": mirror_id, "state": 2})
            self.selected = ("campaign_root_weights", len(runtime["root_weights"]) - 1)
        elif tool == "campaign_anchor":
            runtime = self._ensure_campaign_runtime("ragnarok_sanctum")
            if runtime is None: return False
            if runtime["anchors"]:
                self.message = "A Ragnarok sanctum supports one root anchor"
                return False
            controller_id = self._ensure_campaign_device(
                "root-valve", "Sanctum root valve", x - 100.0, y,
                initial_state=False,
            )
            object_id = self._unique_id("root-anchor-object")
            for rune_id, rune_x in (("fjord-rune-a", x - 280.0),
                                    ("fjord-rune-b", x - 220.0),
                                    ("fjord-rune-c", x - 160.0)):
                self._ensure_campaign_device(
                    rune_id, rune_id.replace("-", " ").title(), rune_x, y,
                    initial_state=True,
                )
            self._ensure_campaign_device(
                "sanctum-wheel", "Sanctum wheel", x + 420.0, y,
                state_cycle=4, initial_state=0,
            )
            plate_id = self._ensure_campaign_device(
                "root-cradle", "Sanctum root cradle", x + 230.0, y,
            )
            target_x = x + 220.0
            bounds = [max(0.0, x - 260.0), min(float(self.doc.get("width", 4800)) - 28.0, x + 360.0),
                      max(0.0, y - 110.0), min(float(self.doc.get("height", 840)) - 23.0, y + 110.0)]
            self.doc.setdefault("movable_objects", []).append({
                "id": object_id, "x": x, "y": y, "w": 56.0, "h": 46.0,
                "bounds": bounds, "stops": [[x, y], [target_x, y]],
                "snap_radius": 34.0, "field_response_tags": ["attractible", "repellible"],
                "requires": [{"id": controller_id, "state": True}],
            })
            self.doc.setdefault("movable_fields", []).append({
                "id": self._unique_id("sanctum-anchor-field"), "controller_id": controller_id,
                "x": x, "y": y, "radius": 280.0, "strength": 220.0,
                "object_ids": [object_id], "stop_radius": 18.0,
                "requires": [{"id": controller_id, "state": True}],
            })
            runtime["anchors"].append({
                "id": self._unique_id("campaign-anchor"), "object_id": object_id,
                "plate_id": plate_id, "x": x - 28.0, "y": y - 23.0, "w": 56.0, "h": 46.0,
                "start_x": x, "start_y": y, "target_x": target_x, "target_y": y,
                "min_x": bounds[0], "max_x": bounds[1],
                "min_y": bounds[2], "max_y": bounds[3],
                "plate_x": target_x - 54.0, "plate_y": y - 26.0,
                "plate_w": 108.0, "plate_h": 52.0,
                "target_stop": 1, "snap_radius": 34.0,
                "movement_speed": 220.0,
                "gate": [{"id": controller_id, "state": True}],
            })
            self.selected = ("campaign_anchors", 0)
        else:
            return False
        return True

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool in {"pan", "erase"}:
            return
        if tool in ENEMY_TYPES and not self._required_doc_value("platforms"):
            self.message = "Add a platform before placing an enemy"
            return
        if tool == "magnetic_field" and (
            not self.doc.get("puzzle_devices") or not self.doc.get("movable_objects")
        ):
            self.message = "Add a puzzle device controller and movable object before placing a magnetic field"
            return
        if tool == "movable_stop" and (
            not self.selected or self.selected[0] != "movable_objects"
            or not 0 <= self.selected[1] < len(self.doc.get("movable_objects", []))
        ):
            self.message = "Select a movable object, then click to add a stop"
            return
        if tool == "kelp_field" and not self.doc.get("puzzle_devices"):
            self.message = "Add a puzzle device before placing a kelp field"
            return
        if tool == "pressure_relay":
            pressure = self.doc.get("pressure_profile", {})
            if not isinstance(pressure, dict) or not pressure.get("emitters"):
                self.message = "Add a pressure emitter before placing a relay"
                return
        if tool == "companion_task" and not any(
            isinstance(device, dict) and device.get("id")
            for device in self.doc.get("puzzle_devices", [])
        ):
            self.message = "Add a puzzle device before placing a companion task target"
            return
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        if tool == "tide_pool":
            # A single click should create a usable default-sized pool, just
            # like the other rectangle-based palette tools.
            half_width, half_height = 120.0, 80.0
            self.place_rectangle(
                (max(0.0, x - half_width), max(0.0, y - half_height)),
                (x + half_width, y + half_height),
            )
            return
        self.snapshot()
        if tool.startswith("campaign_"):
            if self._place_campaign_runtime_tool(tool, x, y):
                self.selected_items = {self.selected} if self.selected else set()
                return
            return
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self._required_doc_value("platforms").append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self._required_doc_value("platforms")) - 1)
        elif tool in ("spikes", "vent"):
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc.get("hazards", [])) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self._required_doc_value("platforms")
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc.get("enemies", []).append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc.get("enemies", [])) - 1)
        elif tool == "acoustic_chamber":
            # Keyboard/single-click placement uses a useful default chamber;
            # pointer drag placement can still size it precisely.
            memory = self._ensure_acoustic_memory_profile()
            memory["bounds"] = {
                "x": max(0.0, float(x) - 180.0),
                "y": max(0.0, float(y) - 120.0),
                "w": 360.0,
                "h": 240.0,
            }
            self.selected = ("acoustic_chamber", 0)
        elif tool == "air_pocket":
            # Single-click/keyboard placement creates a standard refill pocket;
            # drag placement remains available for precise dimensions.
            profile = self._ensure_breath_profile()
            pockets = profile.setdefault("pockets", [])
            pocket_width, pocket_height = 100.0, 80.0
            left = max(0.0, min(
                float(self.doc.get("width", 4800)) - pocket_width,
                float(x) - pocket_width / 2,
            ))
            top = max(0.0, min(
                float(self.doc.get("height", 840)) - pocket_height,
                float(y) - pocket_height / 2,
            ))
            pockets.append({
                "id": self._unique_id("air-pocket"),
                "x": left, "y": top, "w": pocket_width, "h": pocket_height,
            })
            self.selected = ("breath_pockets", len(pockets) - 1)
        elif tool == "shade_plate":
            # Single-click/keyboard placement creates a standard plate centred
            # on the cursor; drag placement remains available for custom sizing.
            shade = self._ensure_shade_profile()
            plates = shade.setdefault("plates", [])
            devices = self.doc.get("puzzle_devices", [])
            plate_width, plate_height = 116.0, 48.0
            left = max(0.0, min(
                float(self.doc.get("width", 4800)) - plate_width,
                float(x) - plate_width / 2,
            ))
            top = max(0.0, min(
                float(self.doc.get("height", 840)) - plate_height,
                float(y) - plate_height / 2,
            ))
            plates.append({
                "device_id": str(devices[0].get("id", "")) if devices else "",
                "x": left, "y": top, "w": plate_width, "h": plate_height,
                "active_state": True, "inactive_state": False,
            })
            self.selected = ("shade_plates", len(plates) - 1)
        elif tool == "boss_station":
            objective = self.doc.setdefault("objective", {"type": "defeat_boss"})
            objective.setdefault("boss_station", {
                "trigger": "sonar", "x": float(x), "y": float(y),
                "radius": 132.0, "requires_complete": True,
                "window_seconds": 2.0, "cooldown_seconds": 0.0,
                "hint": "GUARDIAN CORE EXPOSED — FIRE!",
            })
            station = objective["boss_station"]
            station["x"], station["y"] = float(x), float(y)
            self.selected = ("boss_station", 0)
        elif tool in {"light_source", "light_mirror", "light_receiver", "light_prism", "light_obstacle"}:
            network = self.doc.setdefault("light_network", {
                "maxBounces": 0, "maxSegments": 64,
                "sources": [], "mirrors": [], "receivers": [], "obstacles": [],
            })
            for section in ("sources", "mirrors", "receivers", "prisms", "obstacles"):
                network.setdefault(section, [])
            if tool == "light_obstacle":
                network["obstacles"].append({
                    "id": self._unique_id("light-obstacle"),
                    "x": float(x) - 32.0, "y": float(y) - 24.0,
                    "w": 64.0, "h": 48.0, "blocksLight": True,
                })
                self.selected = ("light_obstacles", len(network["obstacles"]) - 1)
            elif tool == "light_prism":
                prism_id = self._unique_id("light-prism")
                network["prisms"].append({
                    "id": prism_id, "x": x, "y": y, "radius": 22.0,
                    "outputs": [
                        {"angle": -0.18, "color": "#62e7ff", "intensity": 0.5},
                        {"angle": 0.18, "color": "#ffb45e", "intensity": 0.5},
                    ],
                })
                self.selected = ("light_prisms", len(network["prisms"]) - 1)
            elif tool == "light_source":
                network["sources"].append({
                    "id": self._unique_id("light-source"), "x": x, "y": y,
                    "direction": [1.0, 0.0], "maxDistance": 520.0,
                    "color": "#ffe28a", "harmful": False, "hazardWidth": 18.0,
                })
                self.selected = ("light_sources", len(network["sources"]) - 1)
            else:
                device_id = self._unique_id("light-mirror" if tool == "light_mirror" else "light-receiver")
                self.doc.setdefault("puzzle_devices", []).append({
                    "id": device_id,
                    "label": "Light mirror" if tool == "light_mirror" else "Light receiver",
                    "x": x, "y": y, "initial_state": False, "interaction_radius": 112,
                    "required": True, "transitions": [], "requires": [],
                })
                if tool == "light_mirror":
                    network["mirrors"].append({
                        "deviceId": device_id, "x": x, "y": y, "radius": 26.0,
                        "normals": [[1.0, 0.0]],
                    })
                    self.selected = ("light_mirrors", len(network["mirrors"]) - 1)
                else:
                    network["receivers"].append({"id": device_id, "x": x, "y": y, "radius": 22.0})
                    self.selected = ("light_receivers", len(network["receivers"]) - 1)
        elif tool == "magnetic_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            objects = self.doc.setdefault("movable_objects", [])
            self.doc.setdefault("movable_fields", []).append({"id": self._unique_id("field"), "controller_id": devices[0]["id"], "x": x, "y": y, "radius": 180, "strength": 120, "object_ids": [objects[0]["id"]], "stop_radius": 18, "requires": []})
            self.selected = ("movable_fields", len(self.doc.get("movable_fields", [])) - 1)
        elif tool == "movable_object":
            oid = self._unique_id("movable")
            self.doc.setdefault("movable_objects", []).append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.selected = ("movable_objects", len(self.doc.get("movable_objects", []))-1)
        elif tool == "movable_stop":
            if not self.selected or self.selected[0] != "movable_objects":
                self.message = "Select a movable object, then click to add a stop"
                return
            obj = self.doc.get("movable_objects", [])[self.selected[1]]
            stops = obj.setdefault("stops", [])
            nearby = next((index for index, stop in enumerate(stops)
                           if len(stop) == 2 and math.hypot(float(stop[0])-x, float(stop[1])-y) <= 14), None)
            if nearby is not None:
                stop = stops.pop(nearby)
                if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                    stops.insert(0, stop)
                    self.message = f"Moved stop {nearby+1} to the start of the route"
                else:
                    self.message = f"Removed stop {nearby+1}"
            else:
                stops.append([float(x), float(y)])
                self.message = f"Added stop {len(stops)} to {obj['id']}"
        elif tool == "current_zone":
            self.doc.setdefault("current_zones", []).append({"id": self._unique_id("current"), "x": x-90, "y": y-50, "w": 180, "h": 100, "flow_x": 80.0, "flow_y": 0.0, "mode": "center", "surf_multiplier": 1.0, "exclusions": [], "requires": []})
            self.selected = ("current_zones", len(self.doc.get("current_zones", []))-1)
        elif tool == "echo_surface":
            self.doc.setdefault("echo_surfaces", []).append({
                "id": self._unique_id("echo"), "x": x-45.0, "y": y-25.0,
                "w": 90.0, "h": 50.0, "material": "stone",
            })
            self.selected = ("echo_surfaces", len(self.doc.get("echo_surfaces", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"schema_version": 1, "waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault(
                "surface_profile", {"schema_version": 1, "waterline_y": y, "holes": []}
            )
            profile.setdefault("schema_version", 1)
            profile.setdefault("holes", [])
            profile["holes"].append({
                "id": self._unique_id("opening"), "x": x - 24.0,
                "y": y - 8.0, "w": 48.0, "h": 16.0,
            })
            self.selected = ("surface_openings", len(profile["holes"]) - 1)
        elif tool == "moving_platform":
            platform_id = self._unique_id("floe")
            mooring_id = self._unique_id("floe-mooring")
            self.doc.setdefault("puzzle_devices", []).append({
                "id": mooring_id, "label": "Floe mooring", "x": x + 120.0, "y": y,
                "initial_state": False, "required": True, "interaction_radius": 112,
                "requires": [],
            })
            self.doc.setdefault("moving_platforms", []).append({
                "id": platform_id, "x": x, "y": y, "w": 96.0, "h": 48.0,
                "target_x": x + 180.0, "min_x": max(0.0, x - 64.0),
                "max_x": min(float(self.doc.get("width", 4800)) - 48.0, x + 244.0),
                "min_y": max(24.0, y - 22.0),
                "max_y": min(float(self.doc.get("height", 840)) - 24.0, y + 22.0),
                "mooring_device": mooring_id, "mooring_radius": 12.0,
                "dock_speed": 22.0, "max_speed": 185.0, "damping": 3.6,
                "buoyancy_stiffness": 15.0, "max_push_acceleration": 520.0,
                "water": None, "current": None,
            })
            self.selected = ("moving_platforms", len(self.doc.get("moving_platforms", []))-1)
        elif tool == "gravity_field":
            self.doc.setdefault("gravity_fields", []).append({
                "id": self._unique_id("gravity"), "x": x, "y": y,
                "radius": 180.0, "strength": 150.0, "stop_radius": 4.0,
                "gate_device": None, "gate_state": True,
                "polarity_device": None, "attract_state": 1, "repel_state": 2,
                "max_vx": 500.0, "max_vy": 500.0, "max_delta_time": 0.1,
            })
            self.selected = ("gravity_fields", len(self.doc.get("gravity_fields", []))-1)
        elif tool == "kelp_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            if not devices:
                self.message = "Add a puzzle device before placing a kelp field"
                return
            device = min(
                devices,
                key=lambda item: math.hypot(
                    float(item.get("x", 0.0)) - x,
                    float(item.get("y", 0.0)) - y,
                ),
            )
            self.doc.setdefault("kelp_fields", []).append({
                "id": self._unique_id("kelp-field"),
                "x": x - 80.0, "y": y - 100.0, "w": 160.0, "h": 200.0,
                "initial_growth": 0.0, "growth_rate": 0.65,
                "entangle_strength": 0.55, "flow_response": 0.5,
                "device_id": str(device["id"]), "active_value": True,
                "gate": None, "gate_threshold": 0.94,
            })
            self.selected = ("kelp_fields", len(self.doc.get("kelp_fields", []))-1)
        elif tool == "predator_prey_refuge":
            profile = self._ensure_predator_prey_profile()
            refuges = profile.setdefault("refuges", [])
            refuges.append({
                "id": self._unique_id("refuge"),
                "x": float(x) - 60.0, "y": float(y) - 40.0,
                "w": 120.0, "h": 80.0,
            })
            self.selected = ("predator_prey_refuges", len(refuges) - 1)
        elif tool == "predator_prey_occluder":
            profile = self._ensure_predator_prey_profile()
            occluders = profile.setdefault("occluders", [])
            occluders.append({"id": self._unique_id("hunt-occluder"), "x": max(0.0, float(x) - 60.0), "y": max(0.0, float(y) - 40.0), "w": 120.0, "h": 80.0})
            self.selected = ("predator_prey_occluders", len(occluders) - 1)
        elif tool in {"predator_actor", "prey_actor"}:
            profile = self._ensure_predator_prey_profile()
            role = "predator" if tool == "predator_actor" else "prey"
            species = next((item for item in profile["species"] if item.get("ecosystem_role") == role), None)
            if species is None:
                self.message = f"Add a {role} species definition before placing this actor"
                return
            used = {str(item.get("id")) for item in profile["roster"]}
            number = 1
            while f"{role}-{number}" in used:
                number += 1
            actor_id = f"{role}-{number}"
            profile["roster"].append({
                "id": actor_id, "species_id": str(species["species_id"]),
                "x": float(x), "y": float(y), "active": True,
                "protected": False, "huntable": True,
                "group_id": species.get("group_id"),
            })
            self.selected = ("predator_prey_roster", len(profile["roster"]) - 1)
        elif tool == "acoustic_console":
            memory = self._ensure_acoustic_memory_profile()
            memory.setdefault("console", {})["x"] = float(x)
            memory["console"]["y"] = float(y)
            memory["console"].setdefault("radius", 48.0)
            self.selected = ("acoustic_console", 0)
        elif tool in {"school_start", "school_waypoint", "school_lure", "school_plate", "school_entity_current"}:
            self._place_school_object(tool, float(x), float(y))
        elif tool == "diver_plate":
            self._place_diver_plate(float(x), float(y))
        elif tool == "duet_role_plate":
            self._place_duet_role(float(x), float(y))
        elif tool == "companion_plate":
            self._place_companion_plate(float(x), float(y))
        elif tool == "companion_start":
            companion = self._ensure_companion_profile(x, y)
            companion["start"] = {"x": float(x), "y": float(y)}
            self.selected = ("companion_start", 0)
        elif tool == "companion_task":
            devices = [
                device for device in self.doc.get("puzzle_devices", [])
                if isinstance(device, dict) and device.get("id")
            ]
            if not devices:
                self.message = "Add a puzzle device before placing a companion task target"
                return
            companion = self._ensure_companion_profile(x, y)
            task = companion.setdefault("task", {})
            task["x"], task["y"] = float(x), float(y)
            device_ids = {str(device["id"]) for device in devices}
            if str(task.get("device_id", "")) not in device_ids:
                task["device_id"] = str(devices[0]["id"])
            task.setdefault("state", True)
            self.selected = ("companion_task", 0)
        elif tool == "pressure_emitter":
            profile = self._ensure_pressure_profile()
            emitters = profile.setdefault("emitters", [])
            emitters.append({
                "id": self._unique_id("pressure-emitter"), "x": float(x), "y": float(y),
                "direction": [1.0, 0.0], "range": 420.0, "half_angle": 0.65,
                "strength": 80.0, "cooldown": 0.5, "device_id": None,
            })
            self.selected = ("pressure_emitters", len(emitters) - 1)
        elif tool == "pressure_relay":
            profile = self._ensure_pressure_profile()
            emitters = profile.setdefault("emitters", [])
            if not emitters:
                self.message = "Add a pressure emitter before placing a relay"
                return
            relays = profile.setdefault("relays", [])
            relays.append({
                "id": self._unique_id("pressure-relay"),
                "emitter_id": str(emitters[0].get("id", "")),
                "x": float(x), "y": float(y), "direction": [1.0, 0.0],
                "range": 300.0, "half_angle": 0.7, "strength_multiplier": 1.0,
            })
            self.selected = ("pressure_relays", len(relays) - 1)
        elif tool == "ecosystem_field":
            self.doc.setdefault("ecosystem_fields", []).append({"id": self._unique_id("eco-field"), "type": "attract", "center": [x, y], "radius": 160.0, "strength": 100.0, "falloff": "linear", "targets": ["attractible"], "enabled": True})
            self.selected = ("ecosystem_fields", len(self.doc.get("ecosystem_fields", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault("surface_profile", {"waterline_y": y, "holes": []})
            profile.setdefault("holes", []).append({"id": self._unique_id("opening"), "x": x-24, "y": y-8, "w": 48, "h": 16})
            self.selected = ("surface_profile", 0)
        elif tool == "puzzle_device":
            self.doc.setdefault("puzzle_devices", []).append({
                "id": self._unique_id("device"), "label": "Puzzle device",
                "x": x, "y": y, "initial_state": False, "required": True,
                "interaction_radius": 112, "requires": [],
            })
            self.selected = ("puzzle_devices", len(self.doc.get("puzzle_devices", [])) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool in ("life", "checkpoint", "badge", "pearl"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc.get("decorations", []).append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc.get("decorations", [])) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def light_normal_handle_at(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        """Return the selected mirror's state-indexed normal handle under the cursor."""
        if self.selected is None or self.selected[0] != "light_mirrors":
            return None
        index = self.selected[1]
        mirrors = self.doc.get("light_network", {}).get("mirrors", [])
        if not 0 <= index < len(mirrors):
            return None
        mirror = mirrors[index]
        device = next((item for item in self.doc.get("puzzle_devices", [])
                       if item.get("id") == mirror.get("deviceId")), {})
        state = device.get("initial_state", 0)
        if type(state) is not int:
            return None
        normals = mirror.setdefault("normals", [])
        if not 0 <= state < len(normals):
            return None
        normal = normals[state]
        try:
            nx, ny = (float(normal.get("x")), float(normal.get("y"))) if isinstance(normal, dict) else (float(normal[0]), float(normal[1]))
        except (TypeError, ValueError, IndexError, KeyError):
            return None
        magnitude = math.hypot(nx, ny)
        if magnitude <= 1e-8:
            return None
        centre = (SIDEBAR + (float(mirror["x"]) - self.camera_x) * self.zoom,
                  42 + (float(mirror["y"]) - self.camera_y) * self.zoom)
        radius = max(28.0, float(mirror.get("radius", 26.0)) * self.zoom * 1.8)
        handle = (round(centre[0] + nx / magnitude * radius),
                  round(centre[1] + ny / magnitude * radius))
        return (index, state) if math.hypot(pos[0] - handle[0], pos[1] - handle[1]) <= 12 else None

    def _apply_light_normal_drag(self, pos: tuple[int, int]) -> None:
        if self.light_normal_drag is None:
            return
        index, state = self.light_normal_drag
        mirrors = self.doc.get("light_network", {}).get("mirrors", [])
        if not 0 <= index < len(mirrors):
            return
        world_x, world_y = self.world_pos(pos)
        mirror = mirrors[index]
        dx, dy = world_x - float(mirror["x"]), world_y - float(mirror["y"])
        magnitude = math.hypot(dx, dy)
        if magnitude <= 1e-8:
            return
        normals = mirror.setdefault("normals", [])
        while len(normals) <= state:
            normals.append([1.0, 0.0])
        normals[state] = [round(dx / magnitude, 6), round(dy / magnitude, 6)]
        self.dirty = True

    def resize_handle_at(self, pos: tuple[int, int]) -> str | None:
        if not self.selected:
            return None
        key, index = self.selected
        if key == "light_prisms":
            network = self.doc.get("light_network", {})
            prisms = network.get("prisms", []) if isinstance(network, dict) else []
            if not 0 <= index < len(prisms):
                return None
            prism = prisms[index]
            centre_x = SIDEBAR + (float(prism.get("x", 0.0)) - self.camera_x) * self.zoom
            centre_y = 42 + (float(prism.get("y", 0.0)) - self.camera_y) * self.zoom
            radius_handle = (round(centre_x + max(7.0, float(prism.get("radius", 22.0))) * self.zoom), round(centre_y))
            return geometry.handle_at({"radius": radius_handle}, pos)
        if key == "boss_station":
            station = self.doc.get("objective", {}).get("boss_station")
            if index != 0 or not isinstance(station, dict):
                return None
            radius = max(8.0, float(station.get("radius", 32.0)))
            centre_x = SIDEBAR + (float(station.get("x", 0.0)) - self.camera_x) * self.zoom
            centre_y = 42 + (float(station.get("y", 0.0)) - self.camera_y) * self.zoom
            radius_handle = (round(centre_x + radius * self.zoom), round(centre_y))
            return geometry.handle_at({"radius": radius_handle}, pos)
        bounds = self.object_bounds(key, index)
        if bounds is None or not (
            key == "exit" or key in {
                "platforms", "hazards", "current_zones", "echo_surfaces", "kelp_fields", "light_obstacles",
                "predator_prey_refuges", "surface_openings", "movable_objects",
                "moving_platforms", "acoustic_chamber", "shade_plates", "companion_plates", "predator_prey_occluders", "breath_zone",
                "breath_pockets", "pressure_zone", "pressure_domes", "pressure_fields", "water_volumes",
            }
        ):
            return None
        points = geometry.resize_handle_points(
            bounds, key=key, camera_x=self.camera_x, camera_y=self.camera_y,
            zoom=self.zoom, sidebar=SIDEBAR, topbar=42,
        )
        return geometry.handle_at(points, pos)

    def _apply_resize(self, world: tuple[float, float]) -> None:
        if not self.resize_state: return
        (key, index), handle, original, origin = self.resize_state
        dx, dy = world[0]-origin[0], world[1]-origin[1]
        if not (dx or dy): return
        if not self.resize_snapshotted:
            self.snapshot()
            self.resize_snapshotted = True
        if key == "light_prisms" and handle == "radius":
            network = self.doc.get("light_network", {})
            prisms = network.get("prisms", []) if isinstance(network, dict) else []
            if not 0 <= index < len(prisms):
                return
            prism = prisms[index]
            radius = math.hypot(world[0] - float(prism.get("x", 0.0)),
                                world[1] - float(prism.get("y", 0.0)))
            prism["radius"] = max(7.0, radius)
            self.dirty = True
            return
        if key == "boss_station" and handle == "radius":
            station = self.doc.get("objective", {}).get("boss_station")
            if not isinstance(station, dict):
                return
            radius = math.hypot(
                world[0] - float(station.get("x", 0.0)),
                world[1] - float(station.get("y", 0.0)),
            )
            maximum = math.hypot(
                float(self._required_doc_value("width")),
                float(self._required_doc_value("height")),
            )
            station["radius"] = max(8.0, min(maximum, radius))
            self.dirty = True
            return
        if key == "predator_prey_refuges":
            item = self.doc.get("predator_prey", {}).get("refuges", [])[index]
        elif key == "surface_openings":
            item = self.doc.get("surface_profile", {}).get("holes", [])[index]
        elif key in geometry.PROFILE_ZONE_KEYS:
            item = geometry.profile_item(self.doc, key, index)
            zone = item.get("zone") if isinstance(item, dict) else None
            if not isinstance(zone, list) or len(zone) != 4:
                return
            item = {"x": float(zone[0]), "y": float(zone[1]),
                    "w": float(zone[2]), "h": float(zone[3])}
        elif key in geometry.PROFILE_SINGLE_PATHS or key in geometry.PROFILE_ARRAY_PATHS:
            item = geometry.profile_item(self.doc, key, index)
            if item is None:
                return
        else:
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if handle == "rotate":
            centre = (original.x+original.width/2, original.y+original.height/2)
            start_angle = math.atan2(origin[1]-centre[1], origin[0]-centre[0])
            current_angle = math.atan2(world[1]-centre[1], world[0]-centre[0])
            angle = float(item.get("angle", 0.0)) + current_angle - start_angle
            if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                angle = round(angle / math.radians(5)) * math.radians(5)
            item["angle"] = angle
            return
        left, top, width, height = original.x, original.y, original.width, original.height
        if "w" in handle: left += dx; width -= dx
        if "e" in handle: width += dx
        if "n" in handle: top += dy; height -= dy
        if "s" in handle: height += dy
        if ("w" in handle or "e" in handle) and width < self.grid:
            if "w" in handle: left -= self.grid-width
            width = self.grid
        if ("n" in handle or "s" in handle) and height < self.grid:
            if "n" in handle: top -= self.grid-height
            height = self.grid
        if key in geometry.PROFILE_ZONE_KEYS:
            profile = self.doc.get(geometry.PROFILE_ZONE_KEYS[key], {})
            zone = profile.get("zone") if isinstance(profile, dict) else None
            if isinstance(zone, list):
                zone[:] = [left, top, width, height]
        elif key in {"movable_objects", "moving_platforms"}:
            # These records store their centre, while resize math operates on
            # the rectangle's top-left corner.
            item.update({"x": left + width / 2, "y": top + height / 2,
                         "w": width, "h": height})
        else:
            item.update({"x": left, "y": top, "w": width, "h": height})
            if key == "companion_plates":
                device_id = item.get("device_id")
                device = next((entry for entry in self.doc.get("puzzle_devices", [])
                               if isinstance(entry, dict) and entry.get("id") == device_id), None)
                if device is not None:
                    device["x"] = left + width / 2.0
                    device["y"] = top + height / 2.0
            if key in {"campaign_root_weights", "campaign_anchors"}:
                item["start_x"], item["start_y"] = left + width / 2, top + height / 2
                item["x"], item["y"] = left, top
                movable = next((entry for entry in self.doc.get("movable_objects", [])
                                if isinstance(entry, dict) and entry.get("id") == item.get("object_id")), None)
                if movable is not None:
                    movable["x"], movable["y"] = item["x"], item["y"]
                    movable["w"], movable["h"] = width, height

    def _move_boss_station_by(self, dx: float, dy: float) -> bool:
        station = self.doc.get("objective", {}).get("boss_station")
        if not isinstance(station, dict):
            return False
        radius = max(8.0, float(station.get("radius", 32.0)))
        world_width = float(self._required_doc_value("width"))
        world_height = float(self._required_doc_value("height"))
        station["x"] = max(radius, min(
            max(radius, world_width - radius),
            float(station.get("x", 0.0)) + float(dx),
        ))
        station["y"] = max(radius, min(
            max(radius, world_height - radius),
            float(station.get("y", 0.0)) + float(dy),
        ))
        return True

    def object_bounds(self, key: str, index: int) -> pygame.Rect | None:
        # Keep editor selection bounds identical to geometry hit-testing and
        # box-selection bounds, including each light object's rendered radius.
        return geometry.object_bounds(self.doc, key, index)

    def _selection_item(self, key: str, index: int) -> dict | None:
        """Resolve a selectable canvas object to its authored record."""
        if key in geometry.PROFILE_SINGLE_PATHS or key in geometry.PROFILE_ARRAY_PATHS or key in geometry.PROFILE_ZONE_KEYS:
            return geometry.profile_item(self.doc, key, index)
        if key in {"light_sources", "light_mirrors", "light_receivers", "light_prisms", "light_obstacles"}:
            section = {"light_sources": "sources", "light_mirrors": "mirrors",
                       "light_receivers": "receivers", "light_prisms": "prisms", "light_obstacles": "obstacles"}[key]
            items = self.doc.get("light_network", {}).get(section, [])
        elif key == "surface_openings":
            items = self.doc.get("surface_profile", {}).get("holes", [])
        elif key in {"predator_prey_roster", "predator_prey_refuges"}:
            profile = self.doc.get("predator_prey", {})
            section = "roster" if key == "predator_prey_roster" else "refuges"
            items = profile.get(section, []) if isinstance(profile, dict) else []
        elif key == "boss_station":
            item = self.doc.get("objective", {}).get("boss_station")
            return item if index == 0 and isinstance(item, dict) else None
        elif key in {"start", "exit"}:
            item = self.doc.get(key)
            return item if isinstance(item, dict) else None
        else:
            items = self.doc.get(key, [])
        if not isinstance(items, list) or not 0 <= index < len(items):
            return None
        item = items[index]
        return item if isinstance(item, dict) else None

    def _translate_selection_bounds(self, target: tuple[str, int], rect, dx: float, dy: float) -> None:
        key, index = target
        if key in geometry.PROFILE_SINGLE_PATHS or key in geometry.PROFILE_ARRAY_PATHS or key in geometry.PROFILE_ZONE_KEYS:
            self._translate_profile_canvas_object(key, index, dx, dy)
            return
        item = self._selection_item(key, index)
        if item is None:
            return
        centre = item.get("center")
        if key in {"movable_fields", "ecosystem_fields", "gravity_fields"} and isinstance(centre, (list, tuple)) and len(centre) == 2:
            item["center"] = [float(centre[0]) + dx, float(centre[1]) + dy]
        elif "x" in item and "y" in item:
            item["x"] = float(item["x"]) + dx
            item["y"] = float(item["y"]) + dy
        else:
            return
        if key in {"light_mirrors", "light_receivers"}:
            reference = item.get("deviceId" if key == "light_mirrors" else "id")
            device = next((entry for entry in self.doc.get("puzzle_devices", [])
                           if isinstance(entry, dict) and entry.get("id") == reference), None)
            if device is not None:
                device["x"] = float(device.get("x", 0)) + dx
                device["y"] = float(device.get("y", 0)) + dy

    def align_selection(self, mode: str) -> None:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        targets = [target for target in targets if target[0] not in {"boss", "authored_puzzle_devices"}]
        bounds = [(target, self.object_bounds(*target)) for target in targets]
        bounds = [(target, rect) for target, rect in bounds if rect and self._selection_item(*target)]
        if len(bounds) < 2:
            self.message = "Select at least two editable objects to align"
            return
        if mode not in {"left", "right", "top", "bottom", "center-x", "center-y"}:
            self.message = f"Unknown alignment: {mode}"
            return
        self.snapshot()
        lefts, rights = [r.left for _, r in bounds], [r.right for _, r in bounds]
        tops, bottoms = [r.top for _, r in bounds], [r.bottom for _, r in bounds]
        for target, rect in bounds:
            left, top = rect.left, rect.top
            if mode == "left": left = min(lefts)
            elif mode == "right": left = max(rights) - rect.width
            elif mode == "top": top = min(tops)
            elif mode == "bottom": top = max(bottoms) - rect.height
            elif mode == "center-x": left = (min(lefts) + max(rights)) / 2 - rect.width / 2
            elif mode == "center-y": top = (min(tops) + max(bottoms)) / 2 - rect.height / 2
            dx, dy = left - rect.left, top - rect.top
            if target[0] == "light_sources":
                source = self._selection_item(*target)
                if source is not None:
                    # Source selection bounds use the authored radius.
                    radius = max(5.0, float(source.get("radius", 7.0)))
                    dx = left + radius - float(source.get("x", 0.0))
                    dy = top + radius - float(source.get("y", 0.0))
            self._translate_selection_bounds(target, rect, dx, dy)
        self.message = f"Aligned selection: {mode}"

    def distribute_selection(self, axis: str = "x") -> None:
        if axis not in {"x", "y"}:
            self.message = f"Unknown distribution axis: {axis}"
            return
        targets = [target for target in (self.selected_items or ({self.selected} if self.selected else set()))
                   if target[0] not in {"boss", "authored_puzzle_devices"}
                   and self.object_bounds(*target) is not None and self._selection_item(*target)]
        targets.sort(key=lambda target: self.object_bounds(*target).centerx if axis == "x" else self.object_bounds(*target).centery)
        if len(targets) < 3:
            self.message = "Select at least three editable objects to distribute"
            return
        rects = [self.object_bounds(*target) for target in targets]
        if any(rect is None for rect in rects):
            return
        self.snapshot()
        first = rects[0].centerx if axis == "x" else rects[0].centery
        last = rects[-1].centerx if axis == "x" else rects[-1].centery
        step = (last - first) / (len(rects) - 1)
        for i, target in enumerate(targets[1:-1], 1):
            rect = rects[i]
            desired = first + step * i
            delta = desired - (rect.centerx if axis == "x" else rect.centery)
            self._translate_selection_bounds(target, rect, delta if axis == "x" else 0.0,
                                             delta if axis == "y" else 0.0)
        self.message = "Distributed selection horizontally" if axis == "x" else "Distributed selection vertically"

    def place_rectangle(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        width, height = max(self.grid, right-left), max(self.grid, bottom-top)
        self.snapshot()
        if self.tool.startswith("campaign_"):
            self._place_campaign_runtime_tool(self.tool, left, top, width, height)
            self.selected_items = {self.selected} if self.selected else set()
            return
        if self.tool == "school_entity_current":
            centre_x, centre_y = left + width / 2.0, top + height / 2.0
            self._place_school_object(self.tool, centre_x, centre_y, width, height)
            self.selected_items = {self.selected} if self.selected else set()
            return
        if self.tool == "diver_plate":
            self._place_diver_plate(left + width / 2.0, top + height / 2.0, width, height)
            self.selected_items = {self.selected} if self.selected else set()
            return
        if self.tool == "companion_plate":
            self._place_companion_plate(left + width / 2.0, top + height / 2.0, width, height)
            self.selected_items = {self.selected} if self.selected else set()
            return
        if self.tool == "predator_prey_occluder":
            profile = self._ensure_predator_prey_profile()
            occluders = profile.setdefault("occluders", [])
            occluders.append({"id": self._unique_id("hunt-occluder"), "x": left, "y": top, "w": width, "h": height})
            self.selected = ("predator_prey_occluders", len(occluders) - 1)
            self.selected_items = {self.selected}
            return
        if self.tool == "duet_role_plate":
            self._place_duet_role(left + width / 2.0, top + height / 2.0)
            if self.selected == ("diver_plates", len(self.doc.get("objective", {}).get("diver_plates", [])) - 1):
                plate = self.doc["objective"]["diver_plates"][self.selected[1]]
                plate.update({"x": left, "y": top, "w": width, "h": height})
            self.selected_items = {self.selected} if self.selected else set()
            return
        if self.tool in {"platform", "one_way", "slope"}:
            self._required_doc_value("platforms").append({"id": self._unique_id("platform"), "x": left, "y": top,
                "w": width, "h": height, "one_way": self.tool != "platform",
                "angle": 0.18 if self.tool == "slope" else 0.0})
            self.selected = ("platforms", len(self._required_doc_value("platforms"))-1)
        elif self.tool in {"spikes", "vent"}:
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"), "kind": self.tool,
                "x": left, "y": top, "w": width, "h": height})
            self.selected = ("hazards", len(self.doc.get("hazards", []))-1)
        elif self.tool == "exit":
            self.doc["exit"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("exit", 0)
        elif self.tool == "predator_prey_refuge":
            profile = self._ensure_predator_prey_profile()
            refuges = profile.setdefault("refuges", [])
            used = {str(item.get("id")) for item in refuges}
            number = 1
            while f"prey-refuge-{number}" in used:
                number += 1
            refuges.append({
                "id": f"prey-refuge-{number}", "x": left, "y": top,
                "w": width, "h": height,
            })
            self.selected = ("predator_prey_refuges", len(refuges) - 1)
        elif self.tool == "acoustic_chamber":
            memory = self._ensure_acoustic_memory_profile()
            memory["bounds"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("acoustic_chamber", 0)
        elif self.tool == "shade_plate":
            shade = self._ensure_shade_profile()
            plates = shade.setdefault("plates", [])
            devices = self.doc.get("puzzle_devices", [])
            plates.append({
                "device_id": str(devices[0].get("id", "")) if devices else "",
                "x": left, "y": top, "w": width, "h": height,
                "active_state": True, "inactive_state": False,
            })
            self.selected = ("shade_plates", len(plates) - 1)
        elif self.tool == "breath_zone":
            profile = self._ensure_breath_profile()
            profile["zone"] = [left, top, width, height]
            self.selected = ("breath_zone", 0)
        elif self.tool == "air_pocket":
            profile = self._ensure_breath_profile()
            pockets = profile.setdefault("pockets", [])
            pockets.append({
                "id": self._unique_id("air-pocket"),
                "x": left, "y": top, "w": width, "h": height,
            })
            self.selected = ("breath_pockets", len(pockets) - 1)
        elif self.tool == "pressure_zone":
            profile = self._ensure_pressure_profile()
            profile["zone"] = [left, top, width, height]
            self.selected = ("pressure_zone", 0)
        elif self.tool == "pressure_dome":
            profile = self._ensure_pressure_profile()
            domes = profile.setdefault("domes", [])
            domes.append({
                "id": self._unique_id("pressure-dome"),
                "x": left, "y": top, "w": width, "h": height,
                "device_id": None, "device_value": True,
            })
            self.selected = ("pressure_domes", len(domes) - 1)
        elif self.tool == "pressure_field":
            profile = self._ensure_pressure_profile()
            fields = profile.setdefault("fields", [])
            fields.append({
                "id": self._unique_id("pressure-field"),
                "x": left, "y": top, "w": width, "h": height,
                "vx": 80.0, "vy": 0.0, "strength": 1.0,
                "device_id": None, "device_value": True,
            })
            self.selected = ("pressure_fields", len(fields) - 1)
        elif self.tool == "tide_pool":
            # Tide pools share a sluice and exchange water in opposite directions.
            profile = self.doc.setdefault("pressure_profile", {})
            volumes = profile.setdefault("water_volumes", [])
            device_id = "tide-memory-sluice"
            device = next((item for item in self.doc.setdefault("puzzle_devices", [])
                           if isinstance(item, dict) and item.get("id") == device_id), None)
            if device is None:
                device = {
                    "id": device_id, "label": "Tide-memory sluice",
                    "x": left + width / 2.0, "y": top - 28.0,
                    "initial_state": False, "interaction_radius": 104.0,
                }
                self.doc["puzzle_devices"].append(device)
            hold_device_id = "tide-memory-bell"
            hold_device = next((item for item in self.doc["puzzle_devices"]
                                if isinstance(item, dict) and item.get("id") == hold_device_id), None)
            if hold_device is None:
                hold_device = {
                    "id": hold_device_id, "label": "Tide-memory bell",
                    "x": left + width / 2.0 + 76.0, "y": top - 28.0,
                    "initial_state": False, "interaction_radius": 104.0,
                }
                self.doc["puzzle_devices"].append(hold_device)
            filling = len(volumes) % 2 == 0
            empty_surface = top + height
            full_surface = top + min(18.0, height * 0.12)
            used_pool_ids = {
                str(item.get("id")) for item in volumes if isinstance(item, dict)
            }
            pool_number = 1
            while f"tide-pool-{pool_number}" in used_pool_ids:
                pool_number += 1
            volumes.append({
                "id": f"tide-pool-{pool_number}",
                "x": left, "y": top, "w": width, "h": height,
                "surface_y": empty_surface if filling else full_surface,
                "target_y": full_surface if filling else empty_surface,
                "closed_target_y": empty_surface if filling else full_surface,
                "device_id": device_id, "hold_device_id": hold_device_id,
                "transition_speed": 72.0,
                "buoyancy": 0.42, "drag": 0.18,
            })
            self.selected = ("water_volumes", len(volumes) - 1)
        self.selected_items = {self.selected} if self.selected else set()

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        if self._document_errors():
            return None
        # Use the shared geometry hit regions for every object family. A
        # separate light-network shortcut here used different default radii,
        # making point selection disagree with the rendered bounds.
        return geometry.hit_test(self.doc, point)

    def convert_authored_device(self) -> bool:
        """Copy the selected read-only authored device into editable puzzle_devices (original is kept)."""
        if not self.selected or self.selected[0] != "authored_puzzle_devices":
            self.message = "Select an authored (read-only) puzzle device first"
            return False
        authored = self.doc.get("authored_puzzle", {})
        devices = authored.get("devices", []) if isinstance(authored, dict) else []
        index = self.selected[1]
        if not 0 <= index < len(devices) or not isinstance(devices[index], dict):
            self.message = "That authored device no longer exists"
            return False
        source = devices[index]
        source_id = str(source.get("id", "")).strip()
        editable = self.doc.setdefault("puzzle_devices", [])
        for existing_index, existing in enumerate(editable):
            if isinstance(existing, dict) and existing.get("id") == source_id:
                self.selected = ("puzzle_devices", existing_index)
                self.selected_items = {self.selected}
                self.message = f"{source_id} is already an editable device"
                return True
        self.snapshot()
        used = {str(item.get("id")) for key in ("platforms", "hazards", "enemies", "collectibles", "movable_objects", "movable_fields")
                for item in self.doc.get(key, []) if isinstance(item, dict)}
        new_id = source_id if source_id and source_id not in used else self._unique_id("device")
        requires = []
        for item in source.get("requires", []) or []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                requires.append({"id": item["id"], "state": item.get("state", True)})
            elif isinstance(item, (list, tuple)) and len(item) == 2 and isinstance(item[0], str):
                requires.append({"id": item[0], "state": item[1]})
        record = {
            "id": new_id, "label": str(source.get("label", new_id)),
            "x": float(source.get("x", 0)), "y": float(source.get("y", 0)),
            "initial_state": source.get("initial_state", False),
            "required": bool(source.get("required", True)),
            "interaction_radius": float(source.get("interaction_radius", 112)),
            "requires": requires,
        }
        for flag in ("hidden", "shootable", "external"):
            if flag in source:
                record[flag] = bool(source[flag])
        editable.append(record)
        self.selected = ("puzzle_devices", len(editable) - 1)
        self.selected_items = {self.selected}
        self.message = f"Converted {source_id} to an editable device (original kept)"
        return True
