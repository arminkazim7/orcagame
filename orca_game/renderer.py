"""Pygame scene renderer using the original character, enemy and guardian sprite sheets.

Requirements: OG-RENDER-001, OG-RENDER-002, OG-RENDER-003, OG-L19-002, OG-L20-002, OG-L21-002.
"""

from __future__ import annotations

import math
import random

from .hud import build_hud_chips, level_six_boss_status, score_life_meter

import pygame

from .config import WINDOW_HEIGHT, WINDOW_WIDTH
from .game import Game
from .environment import TrenchLightingSystem
from .sprites import CharacterSpriteSheets
from .enemy_sprites import EnemySpriteSheets
from .boss_sprites import BossSpriteSheets
from .level_eighteen import PRESSURE_DOMES
from .level_seven import ECHO_SURFACES
from .level_eight import LEVEL_EIGHT_ECHO_SURFACES
from .level_nine import LEVEL_NINE_ECHO_SURFACES
from .level_nineteen import LEVEL_NINETEEN_ECHO_SURFACES, FJORD_GRAVITY_FIELD, SHADE_MEMORY_PLATE
from .visuals import PALETTES
from .puzzle import LEVEL_TWO_ECOSYSTEM_FIELDS


def _level_twenty_device_state(world_number: int, device_id: str, value: object) -> object:
    """Normalize Level 20 authored states without bool/int aliasing."""
    if world_number != 20:
        return value
    boolean_ids = {
        "west-root-plate", "east-root-plate", "root-current-valve",
        "hidden-root-rune-a", "hidden-root-rune-b", "world-root-prism",
    }
    integer_ranges = {
        "west-root-weight": range(2),
        "east-root-weight": range(2),
        "yggdrasil-gravity-anchor": range(3),
        "yggdrasil-repel-anchor": range(3),
        "world-tree-mirror": range(4),
    }
    if device_id in boolean_ids:
        return value is True
    allowed = integer_ranges.get(device_id)
    if allowed is not None:
        return value if type(value) is int and value in allowed else 0
    return value


def _level_twenty_device_state(world_number: int, device_id: str, value: object) -> object:
    """Normalize Level 20 authored states without bool/int aliasing."""
    if world_number != 20:
        return value
    boolean_ids = {
        "west-root-plate", "east-root-plate", "root-current-valve",
        "hidden-root-rune-a", "hidden-root-rune-b", "world-root-prism",
    }
    integer_ranges = {
        "west-root-weight": range(2),
        "east-root-weight": range(2),
        "yggdrasil-gravity-anchor": range(3),
        "yggdrasil-repel-anchor": range(3),
        "world-tree-mirror": range(4),
    }
    if device_id in boolean_ids:
        return value is True
    allowed = integer_ranges.get(device_id)
    if allowed is not None:
        return value if type(value) is int and value in allowed else 0
    return value


def _level_twenty_one_device_state(world_number: int, device_id: str, value: object) -> object:
    """Normalize Level 21 authored boolean and integer device state."""
    if world_number != 21:
        return value
    boolean_ids = {
        "fjord-rune-a", "fjord-rune-b", "fjord-rune-c", "root-valve",
        "root-cradle", "hidden-aurora-receiver", "sanctum-prism",
        "sanctum-dawn-role", "sanctum-dusk-role", "sanctum-solo-switch",
        "sanctum-duet-cache",
    }
    integer_ranges = {
        "ragnarok-gravity-anchor": range(3),
        "root-anchor": range(2),
        "sanctum-wheel": range(4),
    }
    if device_id in boolean_ids:
        return value is True
    allowed = integer_ranges.get(device_id)
    if allowed is not None:
        return value if type(value) is int and value in allowed else 0
    return value


def _level_twenty_one_device_state(world_number: int, device_id: str, value: object) -> object:
    """Normalize Level 21 authored boolean and integer device state."""
    if world_number != 21:
        return value
    boolean_ids = {
        "fjord-rune-a", "fjord-rune-b", "fjord-rune-c", "root-valve",
        "root-cradle", "hidden-aurora-receiver", "sanctum-prism",
        "sanctum-dawn-role", "sanctum-dusk-role", "sanctum-solo-switch",
        "sanctum-duet-cache",
    }
    integer_ranges = {
        "ragnarok-gravity-anchor": range(3),
        "root-anchor": range(2),
        "sanctum-wheel": range(4),
    }
    if device_id in boolean_ids:
        return value is True
    allowed = integer_ranges.get(device_id)
    if allowed is not None:
        return value if type(value) is int and value in allowed else 0
    return value


def _hex_colour(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    return tuple(int(text[index:index + 2], 16) for index in (0, 2, 4))


class Renderer:
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT) -> None:
        self.width = width
        self.height = height
        # Font construction is comparatively expensive in Pygame. Keep the
        # handful of runtime sizes alive instead of recreating them every frame.
        self._font_cache: dict[int, pygame.font.Font] = {}
        self.font = self._font(25)
        self.small_font = self._font(20)
        self.character_sprites = CharacterSpriteSheets()
        self.enemy_sprites = EnemySpriteSheets()
        self.boss_sprites = BossSpriteSheets()
        self._background_key: tuple[str, ...] | None = None
        self.background: pygame.Surface | None = None
        self._glow_cache: dict[tuple[int, tuple[int, int, int], int], pygame.Surface] = {}
        rng = random.Random(21)
        self.bubbles = [
            (rng.randrange(0, 4_800), rng.randrange(25, height - 20), rng.randrange(2, 6), rng.random() * math.tau)
            for _ in range(72)
        ]

    def _font(self, size: int) -> pygame.font.Font:
        """Return a shared font instance for a requested pixel size."""
        size = max(1, int(size))
        font = self._font_cache.get(size)
        if font is None:
            font = pygame.font.Font(None, size)
            self._font_cache[size] = font
        return font

    def _make_background(self, palette: tuple[str, str]) -> pygame.Surface:
        top, bottom = map(_hex_colour, palette)
        surface = pygame.Surface((self.width, self.height))
        for y in range(self.height):
            amount = y / max(1, self.height - 1)
            colour = tuple(
                round(start + (end - start) * amount)
                for start, end in zip(top, bottom)
            )
            pygame.draw.line(surface, colour, (0, y), (self.width, y))
        return surface

    def draw(self, screen: pygame.Surface, game: Game) -> None:
        palette_id = getattr(game, "accessibility", {}).get("palette", "ocean")
        palette = PALETTES.get(palette_id, PALETTES["ocean"])
        background = game.world.background if palette_id == "ocean" else tuple(palette["background"])
        background_key = (palette_id, *background)
        if self._background_key != background_key:
            self.background = self._make_background(background)
            self._background_key = background_key
        assert self.background is not None
        screen.blit(self.background, (0, 0))
        self._draw_bioluminescence(screen, game)
        if not getattr(game, "accessibility", {}).get("reduced_motion", False):
            self._draw_bubbles(screen, game.elapsed_seconds, game.camera.x)
        self._draw_decorations(screen, game)
        self._draw_water_volumes(screen, game)
        self._draw_surface(screen, game)
        self._draw_custom_gravity_fields(screen, game)
        self._draw_custom_kelp_fields(screen, game)
        self._draw_platforms(screen, game)
        self._draw_custom_moving_platforms(screen, game)
        self._draw_custom_movable_objects(screen, game)
        self._draw_hazards(screen, game)
        self._draw_currents(screen, game)
        self._draw_custom_current_zones(screen, game)
        self._draw_pressure_domes(screen, game)
        self._draw_light_beams(screen, game)
        self._draw_acoustic_memory(screen, game)
        self._draw_norns_shade(screen, game)
        self._draw_custom_companion(screen, game)
        self._draw_custom_call_waves(screen, game)
        self._draw_custom_school(screen, game)
        self._draw_authored_school(screen, game)
        self._draw_custom_predator_prey(screen, game)
        self._draw_vent_echoes(screen, game)
        self._draw_rift_echoes(screen, game)
        self._draw_collectibles(screen, game)
        if game.is_bonus:
            self._draw_bonus_puzzle(screen, game)
        else:
            self._draw_devices(screen, game)
            if not getattr(game, "is_tide_trial", False):
                self._draw_level_ten_living_systems(screen, game)
                self._draw_level_eleven_living_systems(screen, game)
                self._draw_level_twelve_living_systems(screen, game)
                self._draw_level_thirteen_air_holes(screen, game)
                self._draw_level_two_living_systems(screen, game)
        self._draw_projectiles(screen, game)
        self._draw_exit(screen, game)
        self._draw_enemies(screen, game)
        self._draw_boss(screen, game)
        self._draw_player(screen, game)
        if game.partner is not None:
            self._draw_partner(screen, game)
        self._draw_sonar_markers(screen, game)
        self._draw_trench_darkness(screen, game)
        self._draw_hud(screen, game)
        if game.level_complete:
            self._draw_completion(screen, game)


    def _draw_trench_darkness(self, screen: pygame.Surface, game: Game) -> None:
        """Apply source-authored ambient darkness with player, spore and scenery windows."""
        lighting = getattr(game, "trench_lighting", None)
        if lighting is None or lighting.ambient_alpha <= 0:
            return
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((1, 7, 24, round(lighting.ambient_alpha * 255)))
        players = (game.player, game.partner)
        lights = lighting.sources_for(players, game.projectiles)
        obstacles = tuple(game.active_platforms)
        for light in lights:
            polygon = lighting.visibility_polygon(light, obstacles)
            if len(polygon) < 3:
                continue
            points = [tuple(round(value) for value in game.camera.world_to_screen(x, y))
                      for x, y in polygon]
            centre_x, centre_y = game.camera.world_to_screen(light.x, light.y)
            radius = max(1, round(min(light.radius, lighting.MAX_RADIUS)))
            shape = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.polygon(shape, (255, 255, 255, 255), points)
            gradient = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            for ring in range(16, 0, -1):
                ring_radius = max(1, round(radius * ring / 16))
                alpha = max(0, round(255 * (1.0 - ring / 16)))
                pygame.draw.circle(gradient, (255, 255, 255, alpha),
                                   (radius, radius), ring_radius)
            shape.blit(gradient, (round(centre_x) - radius, round(centre_y) - radius),
                       special_flags=pygame.BLEND_RGBA_MULT)
            overlay.blit(shape, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        screen.blit(overlay, (0, 0))

    def _draw_bioluminescence(self, screen: pygame.Surface, game: Game) -> None:
        """Render bounded, soft local illumination from authored glow sources."""
        for source, x, y in game.bioluminescence.visible_sources(game.camera, self.width, self.height):
            radius = max(24, min(256, round(source.radius)))
            intensity = round(source.intensity * 100)
            key = (radius, source.colour, intensity)
            glow = self._glow_cache.get(key)
            if glow is None:
                diameter = radius * 2
                glow = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
                for ring in range(16, 0, -1):
                    ring_radius = max(1, round(radius * ring / 16))
                    alpha = max(1, round(intensity * (17 - ring) / 17 * 0.65))
                    pygame.draw.circle(glow, (*source.colour, alpha), (radius, radius), ring_radius)
                self._glow_cache[key] = glow
            screen.blit(glow, (round(x) - radius, round(y) - radius))

    @staticmethod
    def _water_volume_render_data(game: Game) -> tuple[dict[str, object], ...]:
        """Combine campaign water visuals with declarative custom-level basins."""
        volumes = list(getattr(game.puzzle, "water_render_data", ()))
        for volume in getattr(game, "custom_water_volumes", ()):
            x, y = float(volume["x"]), float(volume["y"])
            width, height = float(volume["w"]), float(volume["h"])
            surface_y = float(volume.get("surface_y", y + height))
            volumes.append({
                "id": str(volume.get("id", "custom-water")),
                "x": x, "y": y, "width": width, "height": height,
                "surface_y": surface_y,
                "points": ((x, surface_y), (x + width, surface_y)),
            })
        return tuple(volumes)

    def _draw_water_volumes(self, screen: pygame.Surface, game: Game) -> None:
        """Draw authored valve-controlled water bodies behind platforms and actors."""
        for volume in self._water_volume_render_data(game):
            x, y = float(volume["x"]), float(volume["y"])
            width, height = float(volume["width"]), float(volume["height"])
            sx, sy = game.camera.world_to_screen(x, y)
            rect = pygame.Rect(round(sx), round(sy), round(width), round(height))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            surface_y = float(volume["surface_y"])
            _, surface_screen_y = game.camera.world_to_screen(x, surface_y)
            fill_top = max(rect.top, round(surface_screen_y))
            if fill_top < rect.bottom:
                water_layer = pygame.Surface((max(1, rect.width), max(1, rect.bottom - fill_top)), pygame.SRCALPHA)
                water_layer.fill((34, 157, 181, 28))
                screen.blit(water_layer, (rect.left, fill_top))
            points = [game.camera.world_to_screen(px, py) for px, py in volume["points"]]
            if len(points) >= 2:
                pygame.draw.lines(
                    screen, (102, 225, 222), False,
                    [(round(px), round(py)) for px, py in points], 3,
                )
            pygame.draw.rect(screen, (73, 185, 196), rect, width=1, border_radius=8)

    def _draw_surface(self, screen: pygame.Surface, game: Game) -> None:
        """Render the authored Arctic waterline, continuous ice cover and air holes."""
        system = getattr(game, "surface_system", None)
        if system is None:
            return
        profile = system.profile
        water_y = round(game.camera.world_to_screen(0, profile.waterline_y)[1])
        cover_top = round(game.camera.world_to_screen(0, profile.waterline_y - 10)[1])
        cover_colour = (174, 218, 237)
        cursor = 0.0
        for _hole_id, hole_x, _hole_y, hole_width, _hole_height in profile.holes:
            if hole_x > cursor:
                left = round(cursor - game.camera.x)
                right = round(hole_x - game.camera.x)
                pygame.draw.rect(screen, cover_colour, (left, cover_top, max(0, right - left), 10))
            hole_left = round(hole_x - game.camera.x)
            pygame.draw.rect(screen, (73, 151, 185), (hole_left, cover_top, round(hole_width), 10), 2)
            pygame.draw.line(screen, (225, 247, 255), (hole_left + 5, water_y), (hole_left + round(hole_width) - 5, water_y), 2)
            cursor = hole_x + hole_width
        if cursor < game.world.width:
            left = round(cursor - game.camera.x)
            right = round(game.world.width - game.camera.x)
            pygame.draw.rect(screen, cover_colour, (left, cover_top, max(0, right - left), 10))
        pygame.draw.line(screen, (120, 222, 239), (0, water_y), (self.width, water_y), 2)
        for index, actor in enumerate((game.player, game.partner)):
            if actor is None:
                continue
            if system.state_for(index).spyhop_active:
                x, y = game.camera.world_to_screen(actor.center_x, actor.y - 17)
                label = self.small_font.render("SPYHOP", True, (230, 250, 255))
                screen.blit(label, (round(x - label.get_width() / 2), round(y)))
        if system.is_above_surface(game.player):
            cue = self.small_font.render("SPYHOP · DIVE THROUGH THE SAME OPENING", True, (242, 253, 255))
            screen.blit(cue, (max(12, min(self.width - cue.get_width() - 12, self.width // 2 - cue.get_width() // 2)), max(12, cover_top - 30)))

    def _draw_pressure_domes(self, screen: pygame.Surface, game: Game) -> None:
        if game.world.number != 18:
            return
        states = game.puzzle.states
        for dome in PRESSURE_DOMES:
            powered = dome.device_id is None or states.get(dome.device_id) == dome.device_value
            x, y = game.camera.world_to_screen(dome.x, dome.y)
            rect = pygame.Rect(round(x), round(y), round(dome.width), round(dome.height))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            colour = (104, 239, 223) if powered else (76, 115, 142)
            fill = pygame.Surface(rect.size, pygame.SRCALPHA)
            fill.fill((*colour, 22 if powered else 9))
            screen.blit(fill, rect.topleft)
            pygame.draw.ellipse(screen, colour, rect, width=2)

    def _draw_bubbles(self, screen: pygame.Surface, elapsed: float, camera_x: float) -> None:
        for world_x, base_y, radius, phase in self.bubbles:
            screen_x = (world_x - camera_x * 0.22) % (self.width + 80) - 40
            screen_y = (
                base_y - elapsed * (9 + radius * 1.6) + math.sin(elapsed + phase) * 7
            ) % (self.height + 30)
            pygame.draw.circle(
                screen,
                (112, 205, 218),
                (round(screen_x), round(screen_y)),
                radius,
                width=1,
            )

    def _draw_decorations(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        for decoration in game.world.decorations:
            x, y = camera.world_to_screen(decoration.x, decoration.y)
            if x < -90 or x > self.width + 90 or y < -90 or y > self.height + 90:
                continue
            scale = decoration.scale
            base_x, base_y = round(x), round(y)
            stem = (18, 83, 91)
            highlight = (240, 178, 125)
            if decoration.kind.startswith("flora-"):
                # Layered botanical silhouettes sit high in the scenery, behind
                # the active play space; gentle sway is purely visual.
                species = decoration.kind.removeprefix("flora-")
                phase = game.elapsed_seconds * 0.42 + decoration.x * 0.002
                sway = round(math.sin(phase) * 5 * scale)
                palettes = {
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
                    "sea-fan": ((185, 91, 128), (250, 174, 183)),
                    "tube-sponge": ((196, 128, 83), (247, 201, 130)),
                    "pearl-anemone": ((151, 124, 177), (231, 207, 238)),
                    "urn-kelp": ((119, 133, 87), (196, 188, 130)),
                    "relic-fan": ((151, 111, 92), (220, 174, 138)),
                    "mosaic-coral": ((111, 137, 133), (190, 213, 184)),
                    "abyssal-ribbon": ((54, 106, 130), (126, 184, 202)),
                    "ghost-tube-coral": ((113, 145, 167), (204, 225, 238)),
                    "lantern-sponge": ((91, 106, 153), (170, 192, 225)),
                    "spiral-kelp": ((45, 119, 91), (123, 188, 130)),
                    "bladderwrack": ((78, 144, 105), (164, 211, 153)),
                    "seagrass-plume": ((104, 161, 130), (194, 224, 169)),
                    "brinicle-algae": ((77, 151, 174), (166, 226, 232)),
                    "glacier-ribbon": ((104, 157, 190), (197, 230, 246)),
                    "frost-star": ((145, 185, 207), (231, 248, 255)),
                    "vent-plume": ((159, 78, 65), (236, 145, 112)),
                    "sulfur-lace": ((163, 139, 65), (237, 208, 112)),
                    "glass-tubeweed": ((95, 148, 112), (181, 220, 158)),
                    "rune-fan": ((63, 117, 129), (145, 198, 195)),
                    "aurora-lily": ((91, 144, 174), (178, 221, 231)),
                    "fjord-sea-lace": ((133, 111, 174), (210, 192, 234)),
                }
                body, tip = palettes[species]
                height = max(18, round(54 * scale))
                width = max(3, round(5 * scale))
                pygame.draw.line(screen, body, (base_x, base_y), (base_x + sway, base_y - height), width)
                for branch in (-1, 0, 1):
                    offset = round(branch * 12 * scale)
                    end_x = base_x + sway + offset
                    end_y = base_y - round(height * (0.58 + 0.12 * (branch + 1)))
                    pygame.draw.line(screen, body, (base_x + sway // 2, base_y - height // 2), (end_x, end_y), max(2, width - 1))
                    leaf = pygame.Rect(end_x - round(7 * scale), end_y - round(4 * scale), max(7, round(14 * scale)), max(4, round(8 * scale)))
                    pygame.draw.ellipse(screen, tip, leaf)
                pygame.draw.circle(screen, tip, (base_x + sway, base_y - height), max(2, round(3 * scale)))
            elif decoration.kind.startswith("friendly-"):
                # Harmless ambient encounters: slow looping motion, no collision,
                # combat, AI or enemy-spawn registration.
                species = decoration.kind.removeprefix("friendly-")
                phase = game.elapsed_seconds * 0.8 + decoration.x * 0.003
                cx = base_x + round(math.sin(phase) * 18)
                cy = base_y + round(math.sin(phase * 1.4) * 7)
                palette = {
                    "reef-seahorse": ((235, 174, 105), (164, 101, 79)),
                    "bubble-ray": ((112, 205, 215), (55, 139, 166)),
                    "ruin-shrimp": ((225, 147, 103), (153, 85, 72)),
                    "ruin-turtle": ((116, 174, 126), (61, 117, 91)),
                    "abyss-jelly": ((137, 130, 205), (205, 190, 245)),
                    "echo-squid": ((105, 166, 188), (185, 225, 225)),
                    "kelp-seahorse": ((128, 191, 112), (64, 130, 86)),
                    "leaf-ray": ((115, 184, 145), (57, 123, 103)),
                    "ice-seal": ((190, 218, 231), (105, 159, 190)),
                    "snow-jelly": ((177, 219, 240), (235, 249, 255)),
                    "vent-crab": ((211, 125, 91), (130, 75, 67)),
                    "glow-squid": ((111, 183, 177), (196, 247, 215)),
                    "rune-fox": ((203, 147, 100), (247, 207, 135)),
                    "aurora-ray": ((117, 177, 208), (192, 230, 238)),
                    "reef-octopus": ((194, 125, 172), (245, 196, 218)),
                    "ruin-seahorse": ((194, 158, 102), (239, 218, 164)),
                    "glass-eel": ((93, 177, 190), (187, 235, 231)),
                    "kelp-otter": ((145, 117, 83), (211, 190, 145)),
                    "ice-penguin": ((55, 82, 112), (239, 225, 190)),
                    "vent-shrimp": ((229, 119, 89), (255, 195, 135)),
                    "fjord-whale": ((94, 139, 173), (190, 224, 238)),
                }
                body, accent = palette[species]
                size = max(5, round(13 * scale))
                # Add a dark keyline and accent halo for readability on bright scenery.
                halo_radius = max(9, round(size * 2.25))
                pygame.draw.circle(screen, (8, 29, 45), (cx, cy), halo_radius)
                pygame.draw.circle(screen, accent, (cx, cy), halo_radius, width=max(1, round(scale)))
                if species.endswith("ray"):
                    pygame.draw.polygon(screen, body, [(cx - size * 2, cy), (cx, cy - size), (cx + size * 2, cy), (cx, cy + size)])
                    pygame.draw.line(screen, accent, (cx, cy), (cx, cy + size * 2), max(1, round(scale)))
                elif "jelly" in species or "squid" in species:
                    pygame.draw.circle(screen, body, (cx, cy), size)
                    for tentacle in (-1, 0, 1):
                        tx = cx + tentacle * max(3, size // 2)
                        pygame.draw.line(screen, accent, (tx, cy + size - 2), (tx + round(math.sin(phase + tentacle) * 4), cy + size * 2), max(1, round(2 * scale)))
                    pygame.draw.circle(screen, (245, 248, 231), (cx + size // 3, cy - 1), max(1, size // 5))
                elif "turtle" in species or "seal" in species or "fox" in species:
                    pygame.draw.ellipse(screen, body, pygame.Rect(cx - size * 2, cy - size, size * 4, size * 2))
                    pygame.draw.circle(screen, accent, (cx + size, cy - size // 2), max(2, size // 3))
                    pygame.draw.circle(screen, (35, 49, 62), (cx + size + 1, cy - size // 2), 1)
                else:
                    pygame.draw.ellipse(screen, body, pygame.Rect(cx - size, cy - size // 2, size * 2, size))
                    pygame.draw.polygon(screen, accent, [(cx - size, cy), (cx - size * 2, cy - size), (cx - size * 2, cy + size)])
                    pygame.draw.circle(screen, (248, 247, 221), (cx + size // 2, cy - 1), max(2, size // 5))
            elif decoration.kind.startswith("ruin-fish-"):
                # Three harmless species drift through the flooded temple halls.
                species = decoration.kind.removeprefix("ruin-fish-")
                phase = game.elapsed_seconds * 1.15 + decoration.x * 0.004
                fish_x = base_x + round(math.sin(phase) * 23)
                fish_y = base_y + round(math.sin(phase * 1.7) * 6)
                direction = 1 if math.cos(phase) >= 0 else -1
                if species == "gold":
                    body, fin, stripe = (225, 164, 83), (181, 103, 65), (255, 224, 153)
                    width, height = round(25 * scale), round(13 * scale)
                elif species == "glass":
                    body, fin, stripe = (133, 207, 204), (74, 145, 157), (224, 246, 224)
                    width, height = round(29 * scale), round(10 * scale)
                else:
                    body, fin, stripe = (103, 112, 166), (76, 80, 133), (156, 226, 225)
                    width, height = round(22 * scale), round(12 * scale)
                half_w, half_h = max(5, width // 2), max(4, height // 2)
                tail_x = fish_x - direction * half_w
                pygame.draw.polygon(screen, fin, [
                    (tail_x, fish_y),
                    (tail_x - direction * round(8 * scale), fish_y - round(6 * scale)),
                    (tail_x - direction * round(8 * scale), fish_y + round(6 * scale)),
                ])
                body_rect = pygame.Rect(fish_x - half_w, fish_y - half_h, half_w * 2, half_h * 2)
                pygame.draw.ellipse(screen, body, body_rect)
                pygame.draw.ellipse(screen, stripe, body_rect, max(1, round(scale)))
                pygame.draw.polygon(screen, fin, [
                    (fish_x, fish_y), (fish_x - round(3 * scale), fish_y - round(8 * scale)),
                    (fish_x + round(5 * scale), fish_y - half_h),
                ])
                eye_x = fish_x + direction * max(2, round(half_w * 0.55))
                pygame.draw.circle(screen, (248, 247, 221), (eye_x, fish_y - 1), max(2, round(2 * scale)))
                pygame.draw.circle(screen, (35, 49, 62), (eye_x + direction, fish_y - 1), 1)
                if species == "lantern":
                    lure = (fish_x + direction * round(2 * scale), fish_y - half_h - round(7 * scale))
                    pygame.draw.line(screen, stripe, (fish_x, fish_y - half_h), lure, 1)
                    pygame.draw.circle(screen, (194, 248, 218), lure, max(2, round(3 * scale)))
            elif "bubble" in decoration.kind:
                for index in range(5):
                    radius = max(2, round((5 + index % 2 * 2) * scale))
                    pygame.draw.circle(
                        screen, (166, 233, 229),
                        (base_x + (index % 2) * 9, base_y - index * 24),
                        radius, width=1,
                    )
            elif "shell" in decoration.kind or "mosaic" in decoration.kind:
                radius = max(8, round(17 * scale))
                pygame.draw.arc(
                    screen, highlight,
                    pygame.Rect(base_x - radius, base_y - radius, radius * 2, radius * 2),
                    math.pi, math.tau, max(2, round(3 * scale)),
                )
                pygame.draw.line(screen, stem, (base_x - radius, base_y), (base_x + radius, base_y), 3)
            else:
                height = round(42 * scale)
                pygame.draw.line(screen, stem, (base_x, base_y), (base_x, base_y - height), max(3, round(5 * scale)))
                for branch in (-1, 1):
                    pygame.draw.line(
                        screen, stem,
                        (base_x, base_y - round(height * 0.42)),
                        (base_x + round(branch * 20 * scale), base_y - round(height * 0.72)),
                        max(2, round(4 * scale)),
                    )
                    pygame.draw.circle(
                        screen, highlight,
                        (base_x + round(branch * 20 * scale), base_y - round(height * 0.72)),
                        max(3, round(5 * scale)),
                    )
                pygame.draw.circle(screen, (255, 207, 142), (base_x, base_y - height), max(3, round(5 * scale)))

    def _draw_custom_movable_objects(self, screen: pygame.Surface, game: Game) -> None:
        """Draw custom movable bodies and their authored stop/route affordances."""
        simulation = getattr(game, "movable_objects", None)
        if simulation is None:
            return
        camera = game.camera
        for object_id, spec in simulation.specs.items():
            position = simulation.positions[object_id]
            centre = camera.world_to_screen(position["x"], position["y"])
            rect = pygame.Rect(
                round(centre[0] - spec.w / 2),
                round(centre[1] - spec.h / 2),
                max(1, round(spec.w)),
                max(1, round(spec.h)),
            )
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            if len(spec.stops) > 1:
                route = [camera.world_to_screen(x, y) for x, y in spec.stops]
                pygame.draw.lines(screen, (111, 201, 220), False,
                                  [(round(x), round(y)) for x, y in route], 2)
            stop_index = getattr(game, "movable_object_stops", {}).get(object_id, -1)
            fill = (232, 183, 104) if stop_index >= 0 else (157, 145, 190)
            pygame.draw.rect(screen, (24, 42, 63), rect.inflate(6, 6), border_radius=8)
            pygame.draw.rect(screen, fill, rect, border_radius=6)
            pygame.draw.rect(screen, (226, 245, 245), rect, width=2, border_radius=6)
            for index, (stop_x, stop_y) in enumerate(spec.stops):
                sx, sy = camera.world_to_screen(stop_x, stop_y)
                marker_colour = (255, 222, 151) if index == stop_index else (121, 205, 222)
                pygame.draw.circle(screen, marker_colour, (round(sx), round(sy)), 6, width=2)
            label = self.small_font.render(object_id, True, (239, 249, 246))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 18))

    def _draw_platforms(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        palette_id = getattr(game, "accessibility", {}).get("palette", "ocean")
        palette = PALETTES.get(palette_id, PALETTES["ocean"])
        theme = dict(game.world.theme)
        terrain = _hex_colour(theme["terrain"] if palette_id == "ocean" else palette["terrain"])
        trim = _hex_colour(theme["trim"] if palette_id == "ocean" else palette["trim"])
        for platform in game.active_platforms:
            x, y = camera.world_to_screen(platform.x, platform.y)
            if x + platform.width < 0 or x > self.width:
                continue
            rect = pygame.Rect(round(x), round(y), round(platform.width), round(platform.height))
            if platform.id == "garden-flee-light-baffle":
                pygame.draw.rect(screen, (24, 76, 91), rect, border_radius=5)
                pygame.draw.rect(screen, (119, 222, 231), rect, width=3, border_radius=5)
                for offset in range(10, rect.height, 18):
                    pygame.draw.line(
                        screen, (62, 151, 169),
                        (rect.left + 4, rect.top + offset),
                        (rect.right - 4, rect.top + offset - 5), 2,
                    )
            elif platform.id == "upper-reef-seal":
                pygame.draw.rect(screen, (18, 54, 80), rect, border_radius=7)
                pygame.draw.rect(screen, (112, 221, 225), rect, width=3, border_radius=7)
                for offset in range(12, rect.height, 26):
                    pygame.draw.line(screen, (65, 155, 181), (rect.left + 8, rect.top + offset), (rect.right - 8, rect.top + offset), 3)
            elif platform.one_way:
                pygame.draw.rect(screen, terrain, rect, border_radius=8)
                pygame.draw.line(screen, trim, rect.topleft, rect.topright, 4)
                pygame.draw.circle(screen, (255, 224, 168), (rect.left + 18, rect.top + 8), 3)
            else:
                pygame.draw.rect(screen, terrain, rect)
                pygame.draw.rect(screen, trim, (rect.x, rect.y, rect.width, 9))
                for offset in range(35, rect.width, 110):
                    pygame.draw.line(
                        screen,
                        (25, 82, 88),
                        (rect.x + offset, rect.y + 9),
                        (rect.x + offset + 24, rect.y),
                        3,
                    )

    def _draw_hazards(self, screen: pygame.Surface, game: Game) -> None:
        for hazard in game.world.hazards:
            x, y = game.camera.world_to_screen(hazard.x, hazard.y)
            if x + hazard.width < 0 or x > self.width:
                continue
            left, top = round(x), round(y)
            if hazard.kind == "spikes":
                count = max(1, round(hazard.width // 18))
                tooth_width = hazard.width / count
                for index in range(count):
                    x0 = left + round(index * tooth_width)
                    x1 = left + round((index + 1) * tooth_width)
                    pygame.draw.polygon(
                        screen, (239, 131, 117),
                        [(x0, top + round(hazard.height)), (round((x0 + x1) / 2), top), (x1, top + round(hazard.height))],
                    )
            else:
                pygame.draw.ellipse(
                    screen, (24, 97, 108),
                    pygame.Rect(left, top + round(hazard.height * 0.55), round(hazard.width), round(hazard.height * 0.45)),
                )
                for index in range(3):
                    bubble_x = left + round(hazard.width * (0.25 + 0.25 * index))
                    pygame.draw.circle(screen, (170, 239, 224), (bubble_x, top + 8 - index * 5), 4, width=1)

    def _draw_currents(self, screen: pygame.Surface, game: Game) -> None:
        """Show active water-current corridors without obscuring the level art."""
        puzzle = game.puzzle
        for field in getattr(puzzle, "pressure_field_render_data", ()):
            sx, sy = game.camera.world_to_screen(float(field["x"]), float(field["y"]))
            rect = pygame.Rect(round(sx), round(sy), round(float(field["width"])), round(float(field["height"])))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            active = bool(field["active"])
            tint = (255, 190, 112) if active else (128, 154, 169)
            layer = pygame.Surface((max(1, rect.width), max(1, rect.height)), pygame.SRCALPHA)
            layer.fill((*tint, 22 if active else 7))
            screen.blit(layer, rect.topleft)
            pygame.draw.rect(screen, tint, rect, width=2 if active else 1, border_radius=8)
            vx, vy = float(field["vx"]), float(field["vy"])
            magnitude = math.hypot(vx, vy) or 1.0
            ux, uy = vx / magnitude, vy / magnitude
            for index in range(5):
                centre_x = rect.left + 35 + index * max(1, (rect.width - 70) // 4)
                centre_y = rect.centery
                tip = (round(centre_x + ux * 18), round(centre_y + uy * 18))
                pygame.draw.line(screen, tint, (centre_x, centre_y), tip, 2)
                pygame.draw.line(screen, tint, tip,
                                 (round(tip[0] - ux * 7 - uy * 4), round(tip[1] - uy * 7 + ux * 4)), 2)
                pygame.draw.line(screen, tint, tip,
                                 (round(tip[0] - ux * 7 + uy * 4), round(tip[1] - uy * 7 - ux * 4)), 2)
            label = self.small_font.render("PRESSURE FLOW" if active else "PRESSURE SEALED", True, tint)
            screen.blit(label, (rect.left + 8, rect.top + 6))
        if game.world.number == 18:
            warning = float(getattr(puzzle, "pressure_warning_seconds", 0.0))
            pulse = float(getattr(puzzle, "pressure_pulse_seconds", 0.0))
            if warning > 0.0 or pulse > 0.0:
                source = (3000.0, 340.0)
                sx, sy = game.camera.world_to_screen(*source)
                if warning > 0.0:
                    half_angle = 0.52
                    length = 760.0
                    edge_a = (source[0] - math.sin(half_angle) * length,
                              source[1] - math.cos(half_angle) * length)
                    edge_b = (source[0] + math.sin(half_angle) * length,
                              source[1] - math.cos(half_angle) * length)
                    a = game.camera.world_to_screen(*edge_a)
                    b = game.camera.world_to_screen(*edge_b)
                    cone = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                    pygame.draw.polygon(cone, (255, 104, 88, 34),
                                        [(round(sx), round(sy)), (round(a[0]), round(a[1])),
                                         (round(b[0]), round(b[1]))])
                    screen.blit(cone, (0, 0))
                    pygame.draw.line(screen, (255, 137, 111), (round(sx), round(sy)),
                                     (round(a[0]), round(a[1])), 2)
                    pygame.draw.line(screen, (255, 137, 111), (round(sx), round(sy)),
                                     (round(b[0]), round(b[1])), 2)
                    relay_start = game.camera.world_to_screen(3000.0, 280.0)
                    relay_end = game.camera.world_to_screen(3620.0, 280.0)
                    pygame.draw.line(screen, (255, 190, 112),
                                     (round(relay_start[0]), round(relay_start[1])),
                                     (round(relay_end[0]), round(relay_end[1])), 2)
                    label = self.small_font.render("PRESSURE WARNING", True, (255, 190, 145))
                    screen.blit(label, (round(sx - label.get_width() / 2), round(sy + 18)))
                if pulse > 0.0:
                    radius = max(8, round(38.0 * pulse / 0.26))
                    pygame.draw.circle(screen, (111, 240, 224), (round(sx), round(sy)), radius, 3)
        regions = []
        if game.is_bonus:
            for current in puzzle.definition.get("currents", ()):
                condition = current.get("when", {})
                active = True
                if "deviceId" in condition:
                    active = puzzle.states.get(condition["deviceId"]) == condition.get("value")
                if "phaseId" in condition:
                    active = puzzle.phase_active == bool(condition.get("active"))
                if not active:
                    continue
                sx, sy = game.camera.world_to_screen(current["x"], current["y"])
                rect = pygame.Rect(round(sx), round(sy), round(current["w"]), round(current["h"]))
                if rect.right < 0 or rect.left > self.width:
                    continue
                overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
                overlay.fill((95, 220, 220, 18))
                screen.blit(overlay, rect.topleft)
                pygame.draw.rect(screen, (95, 220, 220), rect, width=2, border_radius=8)
                direction = 1 if current["vx"] >= 0 else -1
                for index in range(4):
                    ax = rect.left + 35 + index * max(1, (rect.width - 70) // 3)
                    tip = ax + direction * 13
                    pygame.draw.line(screen, (151, 238, 225), (ax-direction*9, rect.centery), (tip, rect.centery), 2)
                    pygame.draw.line(screen, (151, 238, 225), (tip, rect.centery), (tip-direction*7, rect.centery-6), 2)
                    pygame.draw.line(screen, (151, 238, 225), (tip, rect.centery), (tip-direction*7, rect.centery+6), 2)
            return
        if hasattr(puzzle, "states") and "engine-valve-a" in puzzle.states:
            regions = [
                (puzzle.states["engine-valve-a"], 3220, 280, 500, 175, 1),
                (puzzle.states["engine-valve-b"], 3720, 280, 500, 175, 1),
            ]
        elif hasattr(puzzle, "states") and "reservoir-gate" in puzzle.states:
            regions = [
                (puzzle.states["reservoir-gate"], 1050, 285, 760, 170, 1),
                (puzzle.states["west-current-gate"], 1950, 285, 760, 170, -1),
                (puzzle.states["east-waterwheel-gate"], 2850, 285, 720, 170, 1),
                (puzzle.states["east-waterwheel-gate"], 4000, 280, 280, 175, 1),
            ]
        elif hasattr(puzzle, "states") and "basalt-baffle-a" in puzzle.states:
            regions = [
                (puzzle.states["basalt-baffle-a"] == 1, 560, 280, 850, 180, 1),
                (puzzle.states["basalt-baffle-b"] == 3, 1850, 280, 850, 180, -1),
                (puzzle.states["crystal-regulator"], 3000, 280, 850, 180, 1),
            ]
        elif hasattr(puzzle, "states") and "smoker-burst-valve" in puzzle.states:
            regions = [
                (puzzle.states["west-basalt-baffle"] == 2, 1320, 280, 560, 180, 1),
                (puzzle.phase_active, 2440, 280, 440, 180, 1),
                (puzzle.states["east-basalt-baffle"] == 3, 3340, 280, 560, 180, 1),
            ]
        elif hasattr(puzzle, "states") and "north-station-valve" in puzzle.states:
            regions = [
                (puzzle.states["north-deflector"] == 2, 820, 280, 820, 180, 1),
                (puzzle.states["hidden-sponge-receiver"], 1900, 280, 820, 180, 1),
                (puzzle.states["lower-lock-valve"], 3000, 280, 900, 180, 1),
            ]
        elif hasattr(puzzle, "states") and "west-current-valve" in puzzle.states:
            regions = [(puzzle.states["west-current-valve"], 1280, 285, 340, 175, 1), (puzzle.states["middle-current-valve"], 2580, 285, 240, 175, 1), (puzzle.states["east-current-valve"], 4180, 285, 420, 175, 1)]
        elif hasattr(puzzle, "states") and "kelp-fan" in puzzle.states:
            regions = [
                (puzzle.states["kelp-fan"] == 1, 920, 270, 720, 190, 1),
                (puzzle.states["kelp-fan"] == 1, 1640, 270, 520, 190, 1),
                (puzzle.states["side-root-switch"], 2400, 270, 1320, 190, 1),
            ]
        elif hasattr(puzzle, "states") and "shell-plate" in puzzle.states and puzzle.states["shell-plate"]:
            regions = [(3140, 330, 330, 140, 1)]
        for region in regions:
            if len(region) == 6:
                active, x, y, width, height, direction = region
                if not active:
                    continue
            else:
                x, y, width, height, direction = region
            sx, sy = game.camera.world_to_screen(x, y)
            bounds = pygame.Rect(round(sx), round(sy), round(width), round(height))
            if bounds.right < 0 or bounds.left > self.width or bounds.bottom < 0 or bounds.top > self.height:
                continue
            overlay = pygame.Surface((max(1, bounds.width), max(1, bounds.height)), pygame.SRCALPHA)
            overlay.fill((95, 220, 220, 18))
            screen.blit(overlay, bounds.topleft)
            centre_y = bounds.centery
            for index in range(5):
                arrow_x = bounds.left + 35 + index * max(1, (bounds.width - 70) // 4)
                tip_x = arrow_x + direction * 13
                pygame.draw.line(screen, (151, 238, 225), (arrow_x - direction * 9, centre_y), (tip_x, centre_y), 2)
                pygame.draw.line(screen, (151, 238, 225), (tip_x, centre_y), (tip_x - direction * 7, centre_y - 6), 2)
                pygame.draw.line(screen, (151, 238, 225), (tip_x, centre_y), (tip_x - direction * 7, centre_y + 6), 2)

        if hasattr(puzzle, "phase_active") and "smoker-burst-valve" in getattr(puzzle, "states", {}):
            phase_label = "SMOKER PULSE  ·  SURGE" if puzzle.phase_active else "SMOKER PULSE  ·  QUIET"
            phase_x, phase_y = game.camera.world_to_screen(2650, 238)
            phase_surface = self.small_font.render(phase_label, True, (255, 207, 151) if puzzle.phase_active else (174, 202, 215))
            screen.blit(phase_surface, (round(phase_x - phase_surface.get_width() / 2), round(phase_y - 20)))

        if hasattr(puzzle, "thermal_exposure") and "smoker-burst-valve" in getattr(puzzle, "states", {}):
            thermal = (
                (puzzle.phase_active, 2380, 270, 520, 185, (255, 113, 77), "HOT SMOKER PLUME"),
                (puzzle.states["smoker-burst-valve"], 2940, 270, 430, 185, (105, 190, 238), "COOLING FLOW"),
            )
            for active, wx, wy, ww, wh, tint, label_text in thermal:
                if not active:
                    continue
                sx, sy = game.camera.world_to_screen(wx, wy)
                rect = pygame.Rect(round(sx), round(sy), round(ww), round(wh))
                if rect.right < 0 or rect.left > self.width:
                    continue
                layer = pygame.Surface(rect.size, pygame.SRCALPHA)
                layer.fill((*tint, 24))
                screen.blit(layer, rect.topleft)
                pygame.draw.rect(screen, tint, rect, width=2, border_radius=8)
                label = self.small_font.render(label_text, True, tint)
                screen.blit(label, (rect.left + 8, rect.top + 7))

        warning = getattr(puzzle, "pressure_warning_seconds", 0.0)
        pulse = getattr(puzzle, "pressure_pulse_seconds", 0.0)
        if warning > 0 or pulse > 0:
            origin = (2180, 345) if "smoker-burst-valve" in getattr(puzzle, "states", {}) else (700, 340)
            ox, oy = game.camera.world_to_screen(*origin)
            end_a = game.camera.world_to_screen(origin[0] + 700, origin[1] - 310)
            end_b = game.camera.world_to_screen(origin[0] + 700, origin[1] + 310)
            tint = (255, 179, 112) if warning > 0 else (140, 240, 218)
            pygame.draw.line(screen, tint, (round(ox), round(oy)), (round(end_a[0]), round(end_a[1])), 2)
            pygame.draw.line(screen, tint, (round(ox), round(oy)), (round(end_b[0]), round(end_b[1])), 2)

    def _draw_light_beams(self, screen: pygame.Surface, game: Game) -> None:
        """Draw the current optical paths, including the harmful red sentinel ray."""
        for beam in getattr(game.puzzle, "beam_segments", ()):
            x1, y1 = game.camera.world_to_screen(*beam["from"])
            x2, y2 = game.camera.world_to_screen(*beam["to"])
            colour = _hex_colour(str(beam["colour"]))
            width = max(1, round(float(beam["width"])))
            # A dark outer line keeps the light readable over both pale and dark terrain.
            pygame.draw.line(
                screen, (7, 28, 43), (round(x1), round(y1)), (round(x2), round(y2)),
                width=max(3, width + 5),
            )
            pygame.draw.line(
                screen, colour, (round(x1), round(y1)), (round(x2), round(y2)),
                width=width,
            )
            if beam["harmful"]:
                for pulse in range(3):
                    offset = (game.elapsed_seconds * 95 + pulse * 34) % max(1.0, math.hypot(x2 - x1, y2 - y1))
                    ratio = offset / max(1.0, math.hypot(x2 - x1, y2 - y1))
                    pygame.draw.circle(
                        screen, (255, 242, 222),
                        (round(x1 + (x2 - x1) * ratio), round(y1 + (y2 - y1) * ratio)),
                        3,
                    )

    def _draw_collectibles(self, screen: pygame.Surface, game: Game) -> None:
        palette = {
            "sea-berry": (255, 183, 109),
            "golden-krill": (255, 220, 111),
            "bubble-shell": (141, 225, 238),
            "life": (255, 139, 158),
            "checkpoint": (128, 232, 198),
            "badge": (255, 232, 151),
            "pearl": (245, 224, 255),
        }
        for item in game.world.collectibles:
            if item.id in game.collected_ids:
                continue
            x, y = game.camera.world_to_screen(item.x, item.y)
            if x < -30 or x > self.width + 30 or y < -30 or y > self.height + 30:
                continue
            colour = palette.get(item.power_up or item.kind, (235, 244, 224))
            if item.kind == "powerup":
                # Power-ups use readable silhouettes rather than interchangeable dots.
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (7, 35, 51), centre, 19)
                pygame.draw.circle(screen, colour, centre, 15, 2)
                if item.power_up == "sea-berry":
                    # Plump berry with a leafy crown and seed highlights.
                    pygame.draw.ellipse(screen, (168, 65, 48), pygame.Rect(round(x - 10), round(y - 9), 20, 20))
                    pygame.draw.ellipse(screen, (255, 139, 91), pygame.Rect(round(x - 8), round(y - 8), 15, 16))
                    pygame.draw.polygon(screen, (88, 190, 112), [(round(x - 8), round(y - 9)), (round(x - 3), round(y - 15)), (round(x), round(y - 9)), (round(x + 5), round(y - 15)), (round(x + 8), round(y - 7)), (round(x + 2), round(y - 5))])
                    for dx, dy in ((-4, -2), (3, 0), (-2, 5), (5, 6)):
                        pygame.draw.circle(screen, (255, 236, 177), (round(x + dx), round(y + dy)), 1)
                    pygame.draw.circle(screen, (255, 220, 184), (round(x - 4), round(y - 4)), 2)
                elif item.power_up == "golden-krill":
                    # Golden krill silhouette with tail, fins and a dark eye.
                    pygame.draw.polygon(screen, (255, 205, 79), [(round(x - 15), round(y)), (round(x - 22), round(y - 7)), (round(x - 21), round(y + 7))])
                    pygame.draw.ellipse(screen, (226, 145, 42), pygame.Rect(round(x - 14), round(y - 8), 27, 16))
                    pygame.draw.ellipse(screen, (255, 218, 91), pygame.Rect(round(x - 11), round(y - 7), 20, 12))
                    pygame.draw.polygon(screen, (255, 183, 63), [(round(x - 3), round(y - 5)), (round(x + 4), round(y - 13)), (round(x + 5), round(y - 3))])
                    pygame.draw.polygon(screen, (255, 183, 63), [(round(x - 3), round(y + 5)), (round(x + 4), round(y + 12)), (round(x + 5), round(y + 3))])
                    pygame.draw.circle(screen, (35, 53, 58), (round(x + 9), round(y - 2)), 2)
                    pygame.draw.line(screen, (255, 244, 184), (round(x - 5), round(y - 5)), (round(x - 3), round(y + 5)), 1)
                elif item.power_up == "bubble-shell":
                    # Ribbed shell with a large floating bubble.
                    pygame.draw.arc(screen, (12, 72, 91), pygame.Rect(round(x - 14), round(y - 5), 28, 19), 0.0, math.pi, 4)
                    pygame.draw.arc(screen, (125, 225, 238), pygame.Rect(round(x - 13), round(y - 8), 26, 22), 0.0, math.pi, 3)
                    for dx in (-8, -3, 3, 8):
                        pygame.draw.line(screen, (183, 245, 249), (round(x + dx), round(y + 1)), (round(x + dx // 2), round(y + 10)), 2)
                    pygame.draw.circle(screen, (195, 247, 255), (round(x + 7), round(y - 10)), 7)
                    pygame.draw.circle(screen, (255, 255, 255), (round(x + 5), round(y - 12)), 2)
                else:
                    pygame.draw.polygon(screen, colour, [(round(x - 12), round(y)), (round(x), round(y - 12)), (round(x + 12), round(y)), (round(x), round(y + 12))])
                continue
            if item.kind == "pearl":
                # Open clam shell with a luminous pearl, distinct from round power-ups.
                pygame.draw.ellipse(screen, (10, 48, 65), pygame.Rect(round(x - 15), round(y - 9), 30, 20))
                pygame.draw.arc(screen, (184, 137, 201), pygame.Rect(round(x - 14), round(y - 12), 28, 20), 0.1, 3.05, 4)
                pygame.draw.arc(screen, (225, 190, 232), pygame.Rect(round(x - 14), round(y - 5), 28, 18), 3.2, 6.1, 4)
                pygame.draw.circle(screen, (255, 250, 255), (round(x), round(y - 2)), 6)
                pygame.draw.circle(screen, (214, 188, 245), (round(x - 2), round(y - 4)), 2)
                continue
            radius = 11 if item.kind == "badge" else 8
            pygame.draw.circle(screen, (10, 48, 65), (round(x), round(y)), radius + 4)
            pygame.draw.circle(screen, colour, (round(x), round(y)), radius)
            pygame.draw.circle(screen, (255, 255, 242), (round(x - 2), round(y - 2)), max(2, radius // 3))

    def _draw_exit(self, screen: pygame.Surface, game: Game) -> None:
        x, y, width, height = game.world.exit_bounds
        screen_x, screen_y = game.camera.world_to_screen(x, y)
        rect = pygame.Rect(round(screen_x), round(screen_y), round(width), round(height))
        if rect.right < 0 or rect.left > self.width:
            return
        guardian_defeated = (game.bonus_encounter is not None and game.bonus_encounter.defeated) if game.is_bonus else game.bosses.defeated
        open_gate = game.puzzle.completed and (
            (game.is_bonus and guardian_defeated) or (not game.is_bonus and (not game.world.boss_id or guardian_defeated))
        )
        fill = (20, 109, 94) if open_gate else (35, 67, 87)
        trim = (159, 245, 220) if open_gate else (116, 161, 181)
        pygame.draw.rect(screen, fill, rect, border_radius=28)
        pygame.draw.rect(screen, trim, rect, width=4, border_radius=28)
        pygame.draw.ellipse(screen, (211, 255, 234), rect.inflate(-18, -22), width=2)
        if not open_gate:
            lock = self.small_font.render("SEALED", True, (216, 233, 239))
            screen.blit(lock, (rect.centerx - lock.get_width() // 2, rect.centery - 8))


    @staticmethod
    def _draw_dashed_line(
        screen: pygame.Surface,
        colour: tuple[int, int, int],
        start: tuple[float, float],
        end: tuple[float, float],
        *,
        dash_length: float = 13.0,
        gap_length: float = 8.0,
        width: int = 2,
    ) -> None:
        """Draw replay echoes with a broken line so they differ from live sonar."""
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if length <= 0.001:
            return
        ux, uy = dx / length, dy / length
        offset = 0.0
        while offset < length:
            finish = min(length, offset + dash_length)
            a = (round(start[0] + ux * offset), round(start[1] + uy * offset))
            b = (round(start[0] + ux * finish), round(start[1] + uy * finish))
            pygame.draw.line(screen, colour, a, b, width)
            offset = finish + gap_length

    def _draw_acoustic_memory(self, screen: pygame.Surface, game: Game) -> None:
        """Show the optional Level 7 chamber, material returns and replay console."""
        puzzle = game.puzzle
        if not hasattr(puzzle, "chamber_bounds"):
            config = getattr(puzzle, "acoustic_memory_config", None)
            if not isinstance(config, dict) or not config:
                return
            bounds = config.get("bounds", {})
            console_data = config.get("console", {})
            if not isinstance(bounds, dict) or not isinstance(console_data, dict):
                return
            sx, sy = game.camera.world_to_screen(float(bounds["x"]), float(bounds["y"]))
            chamber = pygame.Rect(round(sx), round(sy), round(float(bounds["w"])), round(float(bounds["h"])))
            if chamber.right < 0 or chamber.left > self.width:
                return
            veil = pygame.Surface((chamber.width, chamber.height), pygame.SRCALPHA)
            veil.fill((86, 74, 145, 22))
            screen.blit(veil, chamber.topleft)
            pygame.draw.rect(screen, (177, 157, 255), chamber, width=2, border_radius=10)
            required_ids = {str(item) for item in config.get("required_surface_ids", ())}
            material_colours = {
                "stone": (174, 190, 213), "hollow": (207, 165, 255),
                "absorbing": (105, 117, 145), "crystal": (182, 222, 255),
                "soft": (197, 165, 211),
            }
            for surface in puzzle.echo_surfaces:
                if surface.id not in required_ids:
                    continue
                px, py = game.camera.world_to_screen(surface.x, surface.y)
                rect = pygame.Rect(round(px), round(py), round(surface.width), round(surface.height))
                colour = material_colours.get(surface.material, (174, 190, 213))
                pygame.draw.rect(screen, (17, 24, 55), rect, border_radius=6)
                pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
                label = self.small_font.render(surface.material.upper(), True, (230, 225, 255))
                screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 20))
            cx, cy = game.camera.world_to_screen(
                float(console_data["x"]), float(console_data["y"])
            )
            console = (round(cx), round(cy))
            pygame.draw.circle(screen, (19, 27, 62), console, 34)
            pygame.draw.circle(screen, (198, 174, 255), console, 27, width=3)
            prompt = "E: CANCEL" if puzzle.acoustic_playback or puzzle.acoustic_wave_remaining > 0 else "E: REPLAY"
            label = self.small_font.render(
                f"MEMORY CONSOLE  {prompt}  Q RECORD "
                f"{len(puzzle.acoustic_recordings)}/{int(config.get('max_pulses', 4))}",
                True, (244, 238, 255),
            )
            screen.blit(label, (console[0] - label.get_width() // 2, console[1] + 39))
            for pulse in puzzle.acoustic_recordings:
                origin = pulse.get("origin", (0.0, 0.0))
                px, py = game.camera.world_to_screen(float(origin[0]), float(origin[1]))
                pygame.draw.circle(screen, (215, 197, 255), (round(px), round(py)), 7, width=2)
            pulse = puzzle.acoustic_last_replayed
            if pulse is not None and puzzle.acoustic_wave_remaining > 0:
                origin = pulse.get("origin", (0.0, 0.0))
                px, py = game.camera.world_to_screen(float(origin[0]), float(origin[1]))
                progress = 1.0 - max(0.0, puzzle.acoustic_wave_remaining) / 1.25
                radius = max(4, round(game.puzzle.sonar_range * progress))
                pygame.draw.circle(screen, (232, 214, 255), (round(px), round(py)), radius, width=3)
                for echo in pulse.get("echoes", ()):
                    target = echo.get("target", origin)
                    tx, ty = game.camera.world_to_screen(float(target[0]), float(target[1]))
                    pygame.draw.line(
                        screen, (207, 165, 255), (round(px), round(py)),
                        (round(tx), round(ty)), 2,
                    )
            return
        left, top, width, height = puzzle.chamber_bounds
        sx, sy = game.camera.world_to_screen(left, top)
        chamber = pygame.Rect(round(sx), round(sy), round(width), round(height))
        if chamber.right < 0 or chamber.left > self.width:
            return
        veil = pygame.Surface((chamber.width, chamber.height), pygame.SRCALPHA)
        veil.fill((86, 74, 145, 22))
        screen.blit(veil, chamber.topleft)
        pygame.draw.rect(screen, (177, 157, 255), chamber, width=2, border_radius=10)

        material_colours = {
            "stone": (174, 190, 213),
            "hollow": (207, 165, 255),
            "absorbing": (105, 117, 145),
        }
        for surface_id, x, y, w, h, material in ECHO_SURFACES:
            if not surface_id.startswith("memory-"):
                continue
            px, py = game.camera.world_to_screen(x, y)
            rect = pygame.Rect(round(px), round(py), round(w), round(h))
            colour = material_colours[material]
            pygame.draw.rect(screen, (17, 24, 55), rect, border_radius=6)
            pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
            signature = "STONE / SHARP" if material == "stone" else "HOLLOW / RING"
            label = self.small_font.render(signature, True, (230, 225, 255))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 20))

        cx, cy = game.camera.world_to_screen(puzzle.console[0], puzzle.console[1])
        console = (round(cx), round(cy))
        pygame.draw.circle(screen, (19, 27, 62), console, 34)
        pygame.draw.circle(screen, (198, 174, 255), console, 27, width=3)
        pygame.draw.circle(screen, (231, 220, 255), console, 8)
        pygame.draw.circle(screen, (231, 220, 255), console, 17, width=1)
        prompt = "E: CANCEL" if puzzle.playback_active else "E: REPLAY"
        label = self.small_font.render(
            f"MEMORY CONSOLE  {prompt}  Q RECORD {puzzle.recording_count}/4",
            True, (244, 238, 255),
        )
        screen.blit(label, (console[0] - label.get_width() // 2, console[1] + 39))

        for pulse in puzzle.recordings:
            ox, oy = pulse["origin"]
            px, py = game.camera.world_to_screen(ox, oy)
            colour = (215, 197, 255) if pulse["player_index"] == 0 else (134, 220, 255)
            pygame.draw.circle(screen, colour, (round(px), round(py)), 7, width=2)
            tag = self.small_font.render(f"P{int(pulse['player_index']) + 1}", True, colour)
            screen.blit(tag, (round(px) + 9, round(py) - 8))
        for trace in puzzle.echo_traces:
            x1, y1 = game.camera.world_to_screen(trace["x1"], trace["y1"])
            x2, y2 = game.camera.world_to_screen(trace["x2"], trace["y2"])
            intensity = max(0.15, min(1.0, float(trace["intensity"])))
            colour = (180, 205, 235) if trace["signature"] == "sharp" else (207, 165, 255)
            colour = tuple(round(channel * intensity) for channel in colour)
            pygame.draw.line(screen, colour, (round(x1), round(y1)), (round(x2), round(y2)), 2)
        for trace in puzzle.playback_echoes:
            x1, y1 = game.camera.world_to_screen(trace["x1"], trace["y1"])
            x2, y2 = game.camera.world_to_screen(trace["x2"], trace["y2"])
            intensity = max(0.15, min(1.0, float(trace["intensity"])))
            colour = (180, 205, 235) if trace["signature"] == "sharp" else (207, 165, 255)
            colour = tuple(round(channel * intensity) for channel in colour)
            self._draw_dashed_line(
                screen, colour, (x1, y1), (x2, y2), dash_length=13.0, gap_length=8.0, width=2
            )
        for wave in puzzle.playback_waves:
            ox, oy = wave["origin"]
            px, py = game.camera.world_to_screen(ox, oy)
            progress = 1.0 - max(0.0, float(wave["remaining"])) / float(wave["duration"])
            radius = max(4, round(float(wave["range"]) * progress))
            colour = (232, 214, 255) if wave["player_index"] == 0 else (134, 220, 255)
            pygame.draw.circle(screen, colour, (round(px), round(py)), radius, width=3)
            pygame.draw.circle(screen, colour, (round(px), round(py)), 9, width=2)

    def _draw_norns_shade(self, screen: pygame.Surface, game: Game) -> None:
        """Render Level 19's sonar returns, gravity rune field and translucent shade."""
        if game.world.number != 19:
            return
        puzzle = game.puzzle
        camera = game.camera
        material_colours = {
            "stone": (174, 190, 213), "crystal": (182, 222, 255),
            "soft": (197, 165, 211), "absorbing": (105, 117, 145),
        }
        signatures = {"stone": "SHARP", "crystal": "FACETED", "soft": "MUFFLED", "absorbing": "DAMPED"}
        for surface in LEVEL_NINETEEN_ECHO_SURFACES:
            if surface.id not in puzzle.revealed_surfaces:
                continue
            sx, sy = camera.world_to_screen(surface.x, surface.y)
            rect = pygame.Rect(round(sx), round(sy), round(surface.width), round(surface.height))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            colour = material_colours[surface.material]
            pygame.draw.rect(screen, (14, 30, 55), rect, border_radius=6)
            pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
            label = self.small_font.render(signatures[surface.material], True, (233, 244, 255))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 19))

        polarity = puzzle.states.get("fjord-gravity-anchor")
        if (
            type(polarity) is int
            and puzzle.states.get("tide-rune") is True
            and polarity in (1, 2)
        ):
            gx, gy, radius, _strength, _stop = FJORD_GRAVITY_FIELD
            sx, sy = camera.world_to_screen(gx, gy)
            colour = (120, 213, 255) if polarity == 1 else (255, 183, 142)
            pygame.draw.circle(screen, colour, (round(sx), round(sy)), round(radius), width=1)
            pygame.draw.circle(screen, colour, (round(sx), round(sy)), 18, width=3)

        shade_colours = (
            ((174, 196, 255), (225, 235, 255), (231, 238, 255)),
            ((128, 220, 236), (191, 247, 255), (145, 226, 249)),
        )
        for owner_index, shade in enumerate(getattr(game, "shades", ())):
            actor = shade.actor
            if actor is None:
                continue
            sx, sy = camera.world_to_screen(float(actor["x"]), float(actor["y"]))
            rect = pygame.Rect(round(sx), round(sy), round(float(actor["width"])), round(float(actor["height"])))
            layer = pygame.Surface(rect.size, pygame.SRCALPHA)
            outer, edge, inner = shade_colours[owner_index]
            pygame.draw.ellipse(layer, (*outer, 82), layer.get_rect())
            pygame.draw.ellipse(layer, (*edge, 190), layer.get_rect(), width=2)
            pygame.draw.ellipse(layer, (*inner, 100), layer.get_rect().inflate(-12, -10), width=1)
            screen.blit(layer, rect.topleft)
            label = self.small_font.render(f"NORN'S SHADE {owner_index + 1}", True, edge)
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 18))

    def _draw_vent_echoes(self, screen: pygame.Surface, game: Game) -> None:
        """Render Level 8 sonar surfaces once the player has revealed them."""
        puzzle = game.puzzle
        revealed = getattr(puzzle, "revealed_surfaces", set())
        if not revealed:
            return
        colours = {
            "absorbing": (116, 132, 157),
            "hollow": (207, 165, 255),
            "stone": (174, 190, 213),
        }
        surfaces = (
            game.puzzle.echo_surfaces if getattr(game, "is_custom", False)
            else LEVEL_EIGHT_ECHO_SURFACES
        )
        for surface in surfaces:
            if surface.id not in revealed:
                continue
            x, y = game.camera.world_to_screen(surface.x, surface.y)
            rect = pygame.Rect(round(x), round(y), round(surface.width), round(surface.height))
            if rect.right < 0 or rect.left > self.width:
                continue
            colour = colours[surface.material]
            pygame.draw.rect(screen, (17, 24, 55), rect, border_radius=6)
            pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
            label = self.small_font.render(surface.material.upper(), True, (230, 225, 255))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 20))

    def _draw_rift_echoes(self, screen: pygame.Surface, game: Game) -> None:
        """Draw sonar-revealed Level 9 returns with their authored material signature."""
        revealed = getattr(game.puzzle, "revealed_surfaces", set())
        colours = {
            "stone": (174, 190, 213),
            "hollow": (207, 165, 255),
            "absorbing": (105, 117, 145),
        }
        for surface in LEVEL_NINE_ECHO_SURFACES:
            if surface.id not in revealed:
                continue
            sx, sy = game.camera.world_to_screen(surface.x, surface.y)
            rect = pygame.Rect(round(sx), round(sy), round(surface.width), round(surface.height))
            if rect.right < 0 or rect.left > self.width:
                continue
            colour = colours[surface.material]
            pygame.draw.rect(screen, (17, 24, 55), rect, border_radius=6)
            pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
            label = self.small_font.render(surface.material.upper(), True, (230, 225, 255))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 20))

    def _draw_coral_device(
        self, screen: pygame.Surface, centre: tuple[int, int], device_id: str,
        active: bool, elapsed_seconds: float,
    ) -> None:
        """Draw the Living Reef's organic coral, shell and bubble-vent devices."""
        x, y = centre
        palettes = {
            "outer-bud": ((255, 151, 139), (255, 218, 178)),
            "bubble-vent": ((91, 220, 218), (207, 255, 245)),
            "seedshot-bud": ((113, 211, 157), (216, 255, 226)),
            "shell-organism": ((222, 169, 104), (255, 232, 177)),
            "nursery-bud": ((105, 207, 164), (218, 255, 226)),
            "reef-anemone": ((174, 133, 225), (239, 218, 255)),
            "gate-bud": ((247, 132, 125), (255, 218, 177)),
            "blue-anemone": ((92, 170, 224), (207, 245, 255)),
            "crosscurrent-anemone": ((80, 190, 174), (207, 255, 226)),
            "hollow-anemone": ((157, 125, 211), (239, 218, 255)),
            "tide-heart": ((70, 177, 195), (173, 246, 245)),
            "glow-heart": ((218, 151, 66), (255, 232, 157)),
            "deep-echo-shell": ((132, 111, 190), (222, 211, 255)),
            "root-heart": ((92, 166, 112), (204, 255, 190)),
        }
        main, highlight = palettes[device_id]
        if not active:
            main = tuple(round(channel * 0.82 + 28) for channel in main)
        sway = math.sin(elapsed_seconds * 1.8 + x * 0.013) * 2.0

        pygame.draw.ellipse(screen, (15, 54, 66), (x - 27, y + 15, 54, 15))
        pygame.draw.ellipse(screen, (51, 105, 103), (x - 23, y + 16, 46, 8))

        if device_id in {"tide-heart", "glow-heart", "root-heart"}:
            # A luminous reef-heart silhouette, with branching root veins.
            pygame.draw.polygon(screen, main, [
                (x, y + 23), (x - 24, y + 2), (x - 27, y - 10),
                (x - 20, y - 22), (x - 8, y - 23), (x, y - 13),
                (x + 8, y - 23), (x + 20, y - 22), (x + 27, y - 10),
                (x + 24, y + 2),
            ])
            pygame.draw.lines(screen, highlight, False, [
                (x - 18, y - 11), (x - 8, y - 13), (x, y - 3),
                (x + 8, y - 13), (x + 18, y - 11),
            ], 3)
            pygame.draw.line(screen, highlight, (x, y - 3), (x, y + 15), 2)
            pygame.draw.circle(screen, highlight, (x, y - 4), 5)
            return

        if device_id == "deep-echo-shell":
            shell = [
                (x - 25, y + 13), (x - 24, y - 5), (x - 14, y - 20),
                (x, y - 27), (x + 16, y - 19), (x + 25, y - 2),
                (x + 23, y + 13),
            ]
            pygame.draw.polygon(screen, main, shell)
            pygame.draw.lines(screen, highlight, False, shell, 3)
            for offset in (-16, -8, 0, 8, 16):
                pygame.draw.line(screen, highlight, (x, y + 10),
                                 (x + offset, y - 18 + abs(offset) // 3), 2)
            pygame.draw.ellipse(screen, (246, 239, 255), (x - 8, y + 4, 16, 8))
            return

        if device_id == "bubble-vent":
            pygame.draw.ellipse(screen, (24, 91, 101), (x - 20, y - 5, 40, 27))
            pygame.draw.ellipse(screen, main, (x - 16, y - 1, 32, 19), width=3)
            for index, offset in enumerate((-11, 0, 12)):
                rise = math.sin(elapsed_seconds * 2.5 + index) * 3
                radius = 4 + (index % 2)
                pygame.draw.circle(screen, highlight, (round(x + offset), round(y - 13 - rise - index * 8)), radius, width=2)
                pygame.draw.circle(screen, (238, 255, 249), (round(x + offset - 1), round(y - 14 - rise - index * 8)), 1)
            return

        if device_id == "shell-organism":
            shell = [(x - 23, y + 12), (x - 20, y - 4), (x - 10, y - 18),
                     (x, y - 23), (x + 12, y - 16), (x + 22, y + 1), (x + 23, y + 12)]
            pygame.draw.polygon(screen, main, shell)
            pygame.draw.lines(screen, highlight, False, shell, 2)
            for offset in (-14, -7, 0, 7, 14):
                pygame.draw.line(screen, highlight, (x, y + 10), (x + offset, y - 14 + abs(offset) // 2), 2)
            pygame.draw.ellipse(screen, (255, 246, 216), (x - 7, y + 4, 14, 7))
            return

        if device_id in {"reef-anemone", "blue-anemone", "crosscurrent-anemone", "hollow-anemone"}:
            pygame.draw.ellipse(screen, (51, 80, 107), (x - 17, y + 5, 34, 15))
            for tentacle in range(9):
                angle = math.pi + tentacle * math.pi / 8
                length = 19 + (tentacle % 3) * 4
                end_x = round(x + math.cos(angle) * length)
                end_y = round(y + math.sin(angle) * length - 3)
                mid_x = round((x + end_x) / 2 + sway)
                mid_y = round((y + end_y) / 2 - 4)
                pygame.draw.line(screen, main, (x, y + 8), (mid_x, mid_y), 4)
                pygame.draw.line(screen, main, (mid_x, mid_y), (end_x, end_y), 4)
                pygame.draw.circle(screen, highlight, (end_x, end_y), 3)
            pygame.draw.circle(screen, highlight, (x, y + 5), 6)
            return

        # Coral buds are branching organisms, not mechanical switches.
        pygame.draw.line(screen, main, (x, y + 18), (round(x + sway), y - 7), 5)
        branches = [(-19, -12), (-10, -25), (2, -29), (14, -23), (22, -9)]
        for index, (dx, dy) in enumerate(branches):
            branch_x = round(x + dx + sway * (0.4 if index % 2 else -0.4))
            branch_y = y + dy
            pygame.draw.line(screen, main, (round(x + sway), y - 3), (branch_x, branch_y), 5)
            pygame.draw.circle(screen, main, (branch_x, branch_y), 6 if index % 2 else 7)
            pygame.draw.circle(screen, highlight, (branch_x - 2, branch_y - 2), 2)
        pygame.draw.circle(screen, highlight, (round(x + sway), y - 5), 6)
        if device_id == "seedshot-bud":
            pygame.draw.circle(screen, (238, 255, 221), (x, y - 5), 3)
            pygame.draw.circle(screen, (175, 255, 206), (x, y - 5), 12, width=2)
        elif device_id == "nursery-bud":
            for dx, dy in ((-25, 4), (25, 1), (0, -34)):
                pygame.draw.circle(screen, highlight, (x + dx, y + dy), 4)

    def _draw_devices(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        active_colours = {
            "outer-bud": (255, 193, 145),
            "bubble-vent": (129, 231, 218),
            "seedshot-bud": (151, 238, 195),
            "shell-organism": (249, 218, 153),
            "nursery-bud": (143, 226, 190),
            "reef-anemone": (208, 170, 255),
            "gate-bud": (255, 165, 143),
            "blue-anemone": (145, 210, 245),
            "crosscurrent-anemone": (135, 225, 203),
            "hollow-anemone": (205, 178, 245),
            "tide-heart": (109, 220, 232),
            "glow-heart": (255, 208, 126),
            "deep-echo-shell": (191, 176, 255),
            "root-heart": (149, 222, 160),
            "echo-anchor": (190, 174, 255),
            "current-anchor": (104, 221, 235),
            "light-anchor": (255, 224, 153),
            "seedling-bud": (159, 231, 160),
            "kelp-fan": (119, 214, 154),
            "side-root-switch": (188, 224, 145),
            "heart-root-gate": (232, 199, 128),
            "tide-valve": (111, 220, 232),
            "tide-deflector": (165, 236, 208),
            "west-floe": (190, 231, 247), "middle-floe": (190, 231, 247), "east-floe": (190, 231, 247),
            "west-current-valve": (126, 222, 236), "middle-current-valve": (126, 222, 236), "east-current-valve": (126, 222, 236),
            "refraction-mirror": (192, 230, 250), "ice-cyan-receiver": (98, 231, 255), "ice-amber-receiver": (255, 180, 94),
            "west-mooring": (150, 231, 207), "middle-mooring": (150, 231, 207), "east-mooring": (150, 231, 207),
            "spore-pillar-a": (236, 188, 112),
            "spore-pillar-b": (115, 213, 192),
            "spore-pillar-c": (181, 154, 231),
            "root-current-switch": (171, 224, 147),
            "shore-mirror": (155, 232, 247),
            "blue-mirror": (115, 199, 238),
            "hidden-frost-receiver": (184, 245, 255),
            "aurora-mirror": (190, 219, 255),
            "shore-prism": (98, 231, 255),
            "shore-ice-prism": (255, 180, 94),
            "frost-prism": (174, 241, 255),
            "aurora-prism": (98, 231, 255),
            "aurora-ice-prism": (255, 180, 94),
            "low-beacon": (151, 231, 255), "vault-beacon": (176, 222, 255),
            "crown-beacon": (218, 198, 255), "hidden-archive-receiver": (229, 248, 255),
            "prism-wheel": (190, 219, 255), "vault-frost-relay": (160, 235, 255),
            "north-station-valve": (92, 213, 226), "north-pressure-core": (115, 224, 206),
            "north-pressure-cradle": (140, 238, 216), "north-deflector": (105, 204, 235),
            "hidden-sponge-receiver": (167, 245, 214), "lower-lock-valve": (86, 199, 222),
            "transit-relief-wheel": (123, 221, 235),
            "hidden-smoker-receiver": (174, 245, 220), "west-basalt-baffle": (126, 216, 226),
            "smoker-burst-valve": (255, 190, 118), "smoker-core": (170, 212, 224),
            "pressure-coil": (116, 224, 238), "light-coil": (174, 218, 255),
            "intake-valve": (111, 220, 232), "intake-deflector": (165, 236, 208),
            "hidden-echo-receiver": (174, 245, 220), "intake-prism": (98, 231, 255),
            "engine-prism": (98, 231, 255), "engine-heart": (255, 215, 151),
            "hadal-sovereign-station": (255, 190, 118),
            "smoker-cradle": (140, 230, 211), "east-basalt-baffle": (128, 222, 230),
            "smoker-regulator": (165, 244, 210), "smoker-thermal-relay": (255, 160, 112),
            "shore-rune": (225, 205, 151), "tide-rune": (114, 216, 232),
            "sky-rune": (194, 214, 255), "fjord-gravity-anchor": (171, 194, 255),
            "fjord-gate": (197, 224, 247), "fjord-prism": (135, 228, 255),
            "shade-memory-sigil": (211, 180, 255), "shade-memory-plate": (198, 184, 255),
            "shade-secret-switch": (255, 219, 163), "shade-secret-switch": (255, 219, 163), "shade-memory-cache": (236, 214, 166),
            "west-root-weight": (165, 221, 207), "west-root-plate": (130, 228, 198),
            "root-current-valve": (111, 220, 232), "yggdrasil-gravity-anchor": (171, 194, 255),
            "yggdrasil-repel-anchor": (255, 188, 143), "hidden-root-rune-a": (191, 220, 255),
            "hidden-root-rune-b": (191, 220, 255), "east-root-weight": (165, 221, 207),
            "east-root-plate": (130, 228, 198), "world-tree-mirror": (190, 219, 255),
            "world-root-prism": (135, 228, 255),
            "fjord-rune-a": (225, 205, 151), "fjord-rune-b": (114, 216, 232),
            "fjord-rune-c": (194, 214, 255), "ragnarok-gravity-anchor": (171, 194, 255),
            "root-valve": (111, 220, 232), "root-anchor": (165, 221, 207),
            "root-cradle": (130, 228, 198), "hidden-aurora-receiver": (229, 248, 255),
            "sanctum-wheel": (190, 219, 255), "sanctum-prism": (135, 228, 255),
            "sanctum-solo-switch": (255, 219, 163), "sanctum-duet-cache": (236, 214, 166),
        }
        if hasattr(game.puzzle, "frost_bounds") and game.puzzle.states.get("vault-beacon", False):
            fx, fy, fw, fh = game.puzzle.frost_bounds
            sx, sy = camera.world_to_screen(fx, fy)
            frost_rect = pygame.Rect(round(sx), round(sy), round(fw), round(fh))
            if frost_rect.right >= 0 and frost_rect.left <= self.width:
                frost_layer = pygame.Surface(frost_rect.size, pygame.SRCALPHA)
                frost_layer.fill((157, 224, 255, 36))
                screen.blit(frost_layer, frost_rect.topleft)
                pygame.draw.rect(screen, (155, 224, 255), frost_rect, width=2, border_radius=8)
                label = self.small_font.render("AURORA FROST  ·  EXPOSURE", True, (220, 247, 255))
                screen.blit(label, (frost_rect.left + 8, frost_rect.top + 8))
        if getattr(game.puzzle, "pressure_pulse_seconds", 0) > 0:
            ex, ey = camera.world_to_screen(700, 340)
            cx, cy = camera.world_to_screen(game.puzzle.core.x, game.puzzle.core.y)
            pygame.draw.line(screen, (119, 239, 223), (round(ex), round(ey)), (round(cx), round(cy)), 4)
            pygame.draw.circle(screen, (201, 255, 242), (round(cx), round(cy)), 9, width=2)
        for device in game.puzzle.devices:
            if device.hidden and device.id not in getattr(game.puzzle, "revealed", set()):
                continue
            active = game.puzzle.states.get(device.id, False)
            active = _level_twenty_device_state(game.world.number, device.id, active)
            active = _level_twenty_one_device_state(game.world.number, device.id, active)
            active = _level_twenty_one_device_state(game.world.number, device.id, active)
            if device.id == "hadal-sovereign-station":
                active = bool(getattr(game.puzzle, "boss_station_ready", False))
            colour = active_colours.get(device.id, (153, 191, 181)) if active else (117, 165, 172)
            if device.id == "rift-resonant-crystal":
                world_x, world_y = game.puzzle.crystal_position
            elif device.id == "root-seed-stone":
                world_x, world_y = game.puzzle.seed_stone_position
            elif device.id in ("west-floe", "middle-floe", "east-floe"):
                world_x, world_y = game.puzzle.floe_position(device.id)
            elif device.id == "west-root-weight":
                world_x, world_y = game.puzzle.west_weight_position
            elif device.id == "east-root-weight":
                world_x, world_y = game.puzzle.east_weight_position
            elif device.id == "root-anchor":
                world_x, world_y = game.puzzle.root_anchor_position
            else:
                world_x, world_y = device.x, device.y
            x, y = camera.world_to_screen(world_x, world_y)
            if device.shootable and not game.puzzle.states["outer-bud"] and not active:
                continue
            if device.id in {"outer-bud", "bubble-vent", "seedshot-bud", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud", "blue-anemone", "crosscurrent-anemone", "hollow-anemone", "tide-heart", "glow-heart", "deep-echo-shell", "root-heart"}:
                self._draw_coral_device(
                    screen, (round(x), round(y)), device.id, bool(active), game.elapsed_seconds
                )
                if game.puzzle.nearby and game.puzzle.nearby.id == device.id:
                    label = self.small_font.render(device.label, True, (243, 252, 240))
                    screen.blit(label, (round(x - label.get_width() / 2), round(y - 43)))
                    prompt = self.small_font.render("E  INTERACT", True, (255, 224, 168))
                    screen.blit(prompt, (round(x - prompt.get_width() / 2), round(y + 29)))
                # Coral organisms have their own complete artwork. Do not let
                # them fall through to the generic device renderer below.
                continue
            elif device.id in ("west-root-weight", "east-root-weight"):
                weight = pygame.Rect(round(x - 26), round(y - 21), 52, 42)
                pygame.draw.rect(screen, (19, 48, 69), weight.inflate(10, 8), border_radius=7)
                pygame.draw.rect(screen, colour if active else (117, 153, 171), weight, border_radius=5)
                pygame.draw.rect(screen, (225, 247, 248), weight, width=2, border_radius=5)
                pygame.draw.line(screen, (48, 93, 112), (weight.left + 9, weight.centery), (weight.right - 9, weight.centery), 3)
            elif device.id in ("west-root-plate", "east-root-plate"):
                plate = pygame.Rect(round(x - 52), round(y - 25), 104, 50)
                pygame.draw.rect(screen, (18, 48, 68), plate.inflate(8, 8), border_radius=7)
                pygame.draw.rect(screen, colour if active else (111, 148, 166), plate, width=3, border_radius=6)
            elif device.id in ("yggdrasil-gravity-anchor", "yggdrasil-repel-anchor"):
                centre = (round(x), round(y))
                polarity = int(active)
                coil_colour = ((151, 181, 190), (111, 220, 255), (255, 180, 111))[polarity]
                pygame.draw.circle(screen, (18, 49, 66), centre, 28)
                pygame.draw.circle(screen, coil_colour, centre, 22, width=4)
                pygame.draw.circle(screen, coil_colour, centre, 13, width=2)
                sign = ("○", "+", "−")[polarity]
                label = self.font.render(sign, True, (245, 251, 237))
                screen.blit(label, (centre[0] - label.get_width() // 2, centre[1] - label.get_height() // 2))
            elif device.id == "world-tree-mirror":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (18, 49, 66), centre, 27)
                pygame.draw.circle(screen, colour if active == 2 else (112, 149, 166), centre, 21, width=4)
                angle = int(active) * math.pi / 4
                pygame.draw.line(screen, (235, 250, 255), (round(x - math.cos(angle) * 16), round(y - math.sin(angle) * 16)), (round(x + math.cos(angle) * 16), round(y + math.sin(angle) * 16)), 5)
            elif device.id in ("hidden-root-rune-a", "hidden-root-rune-b"):
                rune = (round(x), round(y))
                pygame.draw.circle(screen, (20, 42, 66), rune, 27)
                pygame.draw.polygon(screen, colour if active else (115, 145, 171), [
                    (rune[0], rune[1] - 22), (rune[0] + 18, rune[1]),
                    (rune[0], rune[1] + 22), (rune[0] - 18, rune[1]),
                ], width=4)
            elif device.id == "world-root-prism":
                centre = (round(x), round(y))
                pygame.draw.polygon(screen, colour if active else (105, 145, 171), [
                    (centre[0], centre[1] - 25), (centre[0] + 20, centre[1]),
                    (centre[0], centre[1] + 25), (centre[0] - 20, centre[1]),
                ], width=4)
            elif device.id in ("root-current-valve", "root-valve"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (18, 49, 66), centre, 25)
                pygame.draw.circle(screen, colour if active else (126, 163, 179), centre, 19, width=4)
                for spoke in range(4):
                    angle = spoke * math.pi / 2 + math.pi / 4
                    pygame.draw.line(screen, colour, centre, (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 3)
            elif device.id in ("west-mooring", "middle-mooring", "east-mooring"):
                plate = pygame.Rect(round(x - 48), round(y - 12), 96, 24)
                pygame.draw.rect(screen, (19, 50, 67), plate.inflate(8, 8), border_radius=6)
                pygame.draw.rect(screen, (140, 235, 206) if active else (142, 175, 188), plate, width=3, border_radius=5)
                pygame.draw.arc(screen, (225, 247, 232), plate.inflate(-12, -6), math.pi, math.tau, 3)
            elif device.id in ("west-floe", "middle-floe", "east-floe"):
                floe = pygame.Rect(round(x - 29), round(y - 24), 58, 48)
                angle = game.puzzle.floe_angle(device.id)
                local_points = [(-29, -14), (-19, -24), (21, -20), (29, 12), (12, 24), (-17, 18)]
                def rotate_point(point: tuple[int, int]) -> tuple[int, int]:
                    px, py = point
                    return (round(x + px * math.cos(angle) - py * math.sin(angle)),
                            round(y + px * math.sin(angle) + py * math.cos(angle)))
                outline = [rotate_point(point) for point in local_points]
                pygame.draw.ellipse(screen, (24, 66, 91), floe.inflate(12, 10))
                pygame.draw.polygon(screen, (172, 224, 242), outline)
                pygame.draw.polygon(screen, (231, 250, 255), [rotate_point(p) for p in [(-19, -19), (21, -15), (-5, -6)]], width=2)
                pygame.draw.line(screen, (246, 254, 255), rotate_point((-12, 7)), rotate_point((15, 11)), 2)
            elif device.id in ("west-current-valve", "middle-current-valve", "east-current-valve"):
                wheel = (round(x), round(y))
                colour = (130, 231, 220) if active else (171, 197, 211)
                pygame.draw.circle(screen, (18, 49, 66), wheel, 25)
                pygame.draw.circle(screen, colour, wheel, 19, width=4)
                pygame.draw.circle(screen, colour, wheel, 5)
                for spoke in range(4):
                    angle = spoke * math.pi / 2 + math.pi / 4
                    pygame.draw.line(screen, colour, wheel, (round(x + math.cos(angle) * 16), round(y + math.sin(angle) * 16)), 3)
            elif device.id in ("ice-cyan-receiver", "ice-amber-receiver"):
                receiver = (round(x), round(y))
                colour = (98, 231, 255) if device.id == "ice-cyan-receiver" else (255, 180, 94)
                pygame.draw.circle(screen, (18, 49, 66), receiver, 25)
                pygame.draw.circle(screen, colour if active else (112, 149, 166), receiver, 18, width=4)
                pygame.draw.circle(screen, colour, receiver, 6)
            elif device.id == "north-pressure-core":
                angle = game.puzzle.core_angle
                local = [(-27, -22), (27, -22), (27, 22), (-27, 22)]
                def core_point(point: tuple[int, int]) -> tuple[int, int]:
                    px, py = point
                    return (round(x + px * math.cos(angle) - py * math.sin(angle)),
                            round(y + px * math.sin(angle) + py * math.cos(angle)))
                outline = [core_point(point) for point in local]
                pygame.draw.polygon(screen, (17, 47, 66), [
                    core_point((-32, -26)), core_point((32, -26)),
                    core_point((32, 26)), core_point((-32, 26)),
                ])
                pygame.draw.polygon(screen, (115, 224, 206) if active else (122, 161, 179), outline)
                pygame.draw.polygon(screen, (225, 251, 246), outline, width=2)
                pygame.draw.line(screen, (20, 66, 83), core_point((-18, 0)), core_point((18, 0)), 3)
            elif device.id == "smoker-core":
                core = pygame.Rect(round(x - 27), round(y - 22), 54, 44)
                pygame.draw.rect(screen, (17, 47, 66), core.inflate(10, 8), border_radius=8)
                pygame.draw.rect(screen, (122, 161, 179), core, border_radius=6)
                pygame.draw.rect(screen, (225, 251, 246), core, width=2, border_radius=6)
                pygame.draw.line(screen, (20, 66, 83), (core.left + 9, core.centery), (core.right - 9, core.centery), 3)
            elif device.id in ("west-basalt-baffle", "east-basalt-baffle", "north-deflector"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (16, 43, 62), centre, 25)
                pygame.draw.circle(screen, colour, centre, 20, width=3)
                angle = int(active) * math.pi / 4
                pygame.draw.line(screen, (229, 248, 243), (round(x - math.cos(angle) * 16), round(y - math.sin(angle) * 16)), (round(x + math.cos(angle) * 16), round(y + math.sin(angle) * 16)), 5)
            elif device.id == "hadal-sovereign-station":
                centre = (round(x), round(y))
                ready = bool(getattr(game.puzzle, "boss_station_ready", False))
                exposed = bool(getattr(game.puzzle, "is_boss_vulnerable", lambda: False)())
                station_colour = (255, 222, 153) if exposed else (130, 235, 211) if ready else (126, 163, 179)
                pygame.draw.circle(screen, (14, 39, 59), centre, 34)
                pygame.draw.circle(screen, station_colour, centre, 27, width=4)
                pygame.draw.circle(screen, station_colour, centre, 17, width=2)
                pygame.draw.line(screen, station_colour, (centre[0] - 12, centre[1]), (centre[0] + 12, centre[1]), 3)
                pygame.draw.line(screen, station_colour, (centre[0], centre[1] - 12), (centre[0], centre[1] + 12), 3)
                caption = "CORE EXPOSED" if exposed else "CORE READY" if ready else "WAIT FOR RECOVERY"
                label = self.small_font.render(caption, True, station_colour)
                screen.blit(label, (centre[0] - label.get_width() // 2, centre[1] + 39))
            elif device.id == "intake-deflector":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 44, 62), centre, 25)
                pygame.draw.circle(screen, colour, centre, 19, width=4)
                angle = int(active) * math.pi / 2
                pygame.draw.line(screen, (229, 248, 243),
                                 (round(x - math.cos(angle) * 15), round(y - math.sin(angle) * 15)),
                                 (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 4)
            elif device.id in ("intake-valve", "pressure-coil"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 44, 62), centre, 25)
                pygame.draw.circle(screen, colour, centre, 19, width=4)
                for spoke in range(4):
                    angle = spoke * math.pi / 2 + math.pi / 4
                    pygame.draw.line(screen, colour, centre,
                                     (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 3)
            elif device.id in ("hidden-echo-receiver", "intake-prism", "engine-prism"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 50, 67), centre, 25)
                pygame.draw.polygon(screen, colour, [
                    (centre[0], centre[1] - 20), (centre[0] + 16, centre[1] - 2),
                    (centre[0] + 8, centre[1] + 18), (centre[0] - 8, centre[1] + 18),
                    (centre[0] - 16, centre[1] - 2),
                ], width=3 if not active else 0)
                pygame.draw.circle(screen, (235, 250, 245), centre, 5)
            elif device.id == "engine-heart":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 50, 67), centre, 27)
                pygame.draw.circle(screen, colour, centre, 19, width=4)
                pygame.draw.circle(screen, (255, 245, 205), centre, 8)
            elif device.id == "light-coil":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 44, 62), centre, 25)
                pygame.draw.circle(screen, colour if active else (126, 163, 179), centre, 19, width=4)
                angle = int(active) * math.pi / 2
                pygame.draw.line(screen, (229, 248, 243),
                                 (round(x - math.cos(angle) * 15), round(y - math.sin(angle) * 15)),
                                 (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 4)
            elif device.id in ("smoker-burst-valve", "lower-lock-valve", "transit-relief-wheel", "pressure-coil"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (15, 44, 62), centre, 25)
                pygame.draw.circle(screen, colour if active else (126, 163, 179), centre, 19, width=4)
                for spoke in range(4):
                    angle = spoke * math.pi / 2 + math.pi / 4
                    pygame.draw.line(screen, colour, centre, (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 3)
            elif device.id in ("smoker-thermal-relay", "hidden-smoker-receiver", "smoker-regulator"):
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (16, 43, 62), centre, 23)
                pygame.draw.circle(screen, colour if active else (112, 149, 166), centre, 17, width=4)
                pygame.draw.circle(screen, (230, 252, 246), centre, 5)
            elif device.id == "refraction-mirror":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (22, 53, 69), centre, 25)
                pygame.draw.circle(screen, (173, 221, 240), centre, 19, width=4)
                angle = int(active) * math.pi / 4
                pygame.draw.line(screen, (255, 239, 191), (round(x - math.cos(angle) * 15), round(y - math.sin(angle) * 15)), (round(x + math.cos(angle) * 15), round(y + math.sin(angle) * 15)), 4)
            elif device.id == "rift-resonant-crystal":
                world_x, world_y = game.puzzle.crystal_position
            elif device.id == "root-seed-stone":
                world_x, world_y = game.puzzle.seed_stone_position
            else:
                world_x, world_y = device.x, device.y
            x, y = camera.world_to_screen(world_x, world_y)
            if x < -55 or x > self.width + 55 or y < -55 or y > self.height + 55:
                continue

            if device.id == "shade-memory-plate":
                px, py, pw, ph = SHADE_MEMORY_PLATE
                plate = pygame.Rect(round(x), round(y), round(pw), round(ph))
                pygame.draw.rect(screen, (26, 38, 70), plate.inflate(10, 8), border_radius=7)
                pygame.draw.rect(screen, (206, 192, 255) if active else (117, 139, 173), plate, width=3, border_radius=6)
                pygame.draw.arc(screen, (240, 233, 255), plate.inflate(-12, -8), math.pi, math.tau, 3)
            elif device.id in ("shore-rune", "tide-rune", "sky-rune"):
                rune = (round(x), round(y))
                pygame.draw.circle(screen, (20, 42, 66), rune, 27)
                pygame.draw.polygon(screen, active_colours.get(device.id, (200, 220, 245)) if active else (115, 145, 171), [
                    (rune[0], rune[1] - 22), (rune[0] + 18, rune[1]),
                    (rune[0], rune[1] + 22), (rune[0] - 18, rune[1]),
                ], width=4)
                pygame.draw.line(screen, (239, 248, 255), (rune[0] - 8, rune[1]), (rune[0] + 8, rune[1]), 2)
            elif device.id == "fjord-gravity-anchor":
                coil = (round(x), round(y))
                polarity = int(active)
                coil_colour = ((151, 181, 190), (111, 220, 255), (255, 180, 111))[polarity]
                pygame.draw.circle(screen, (18, 49, 66), coil, 28)
                pygame.draw.circle(screen, coil_colour, coil, 22, width=4)
                pygame.draw.circle(screen, coil_colour, coil, 13, width=2)
                sign = ("○", "+", "−")[polarity]
                label = self.font.render(sign, True, (245, 251, 237))
                screen.blit(label, (coil[0] - label.get_width() // 2, coil[1] - label.get_height() // 2))
            elif device.id == "fjord-gate":
                mirror = (round(x), round(y))
                pygame.draw.circle(screen, (22, 53, 69), mirror, 25)
                pygame.draw.circle(screen, (174, 213, 242) if active == 1 else (112, 149, 166), mirror, 19, width=4)
                angle = int(active) * math.pi / 4
                dx, dy = math.cos(angle) * 15, math.sin(angle) * 15
                pygame.draw.line(screen, (241, 247, 255), (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 4)
            elif device.id in ("sanctum-dawn-role", "sanctum-dusk-role"):
                plate = pygame.Rect(round(x - 55), round(y - 27), 110, 54)
                pygame.draw.rect(screen, (19, 42, 69), plate.inflate(8, 8), border_radius=8)
                plate_colour = (255, 215, 151) if device.id == "sanctum-dawn-role" else (160, 207, 255)
                pygame.draw.rect(screen, plate_colour if active else (106, 139, 165), plate, width=3, border_radius=6)
                rune_label = "DAWN · P1" if device.id == "sanctum-dawn-role" else "DUSK · P2"
                label = self.small_font.render(rune_label, True, (235, 246, 255))
                screen.blit(label, (plate.centerx - label.get_width() // 2, plate.centery - label.get_height() // 2))
            elif device.id == "sanctum-solo-switch":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (20, 46, 66), centre, 25)
                pygame.draw.circle(screen, (255, 219, 163) if active else (112, 149, 171), centre, 19, width=4)
                pygame.draw.line(screen, (255, 235, 190), (centre[0] - 10, centre[1]), (centre[0] + 10, centre[1]), 3)
                pygame.draw.line(screen, (255, 235, 190), (centre[0], centre[1] - 10), (centre[0], centre[1] + 10), 3)
            elif device.id == "sanctum-duet-cache":
                centre = (round(x), round(y))
                pygame.draw.circle(screen, (20, 46, 66), centre, 28)
                pygame.draw.circle(screen, (236, 214, 166) if active else (111, 143, 166), centre, 21, width=4)
                pygame.draw.circle(screen, (255, 244, 211), centre, 7, width=2)
            elif device.id == "fjord-prism":
                prism = (round(x), round(y))
                pygame.draw.circle(screen, (15, 50, 67), prism, 25)
                pygame.draw.polygon(screen, (150, 224, 255) if active else (106, 151, 174), [
                    (prism[0], prism[1] - 20), (prism[0] + 16, prism[1] - 2),
                    (prism[0] + 8, prism[1] + 18), (prism[0] - 8, prism[1] + 18),
                    (prism[0] - 16, prism[1] - 2),
                ])
            elif device.id == "rift-resonant-crystal":
                crystal = pygame.Rect(round(x - 24), round(y - 19), 48, 38)
                pygame.draw.ellipse(screen, (22, 30, 65), crystal.inflate(14, 12))
                pygame.draw.polygon(screen, (143, 111, 216), [
                    (crystal.centerx, crystal.top), (crystal.right, crystal.centery),
                    (crystal.centerx, crystal.bottom), (crystal.left, crystal.centery),
                ])
                pygame.draw.polygon(screen, (226, 209, 255), [
                    (crystal.centerx, crystal.top), (crystal.centerx, crystal.bottom),
                    (crystal.left, crystal.centery),
                ], width=2)
                pygame.draw.circle(screen, (255, 244, 202), crystal.center, 4)
            elif device.id == "weight-gallery":
                block = pygame.Rect(round(x - 24), round(y - 20), 48, 40)
                pygame.draw.polygon(screen, (111, 126, 128), [
                    (block.left + 5, block.top + 6),
                    (block.right - 8, block.top),
                    (block.right, block.bottom - 7),
                    (block.left + 7, block.bottom),
                ])
                pygame.draw.polygon(screen, (202, 212, 204), [
                    (block.left + 5, block.top + 6),
                    (block.right - 8, block.top),
                    (block.right - 5, block.top + 5),
                    (block.left + 8, block.top + 12),
                ])
                pygame.draw.rect(screen, (55, 74, 84), block, width=2, border_radius=4)
            elif device.id in ("colossus-pressure-plate", "colossus-core-cradle-west", "colossus-core-cradle-east"):
                plate = pygame.Rect(round(x - 35), round(y - 13), 70, 26)
                active_plate = bool(active)
                pygame.draw.rect(screen, (21, 51, 65), plate.inflate(8, 8), border_radius=6)
                pygame.draw.rect(screen, (136, 239, 195) if active_plate else (167, 187, 190), plate, width=3, border_radius=5)
                pygame.draw.arc(screen, (233, 239, 207), plate.inflate(-12, -6), math.pi, math.tau, 3)
            elif device.id == "colossus-magnetic-core":
                core = pygame.Rect(round(x - 27), round(y - 21), 54, 42)
                pygame.draw.ellipse(screen, (13, 49, 68), core.inflate(12, 12))
                pygame.draw.ellipse(screen, (82, 166, 194), core)
                pygame.draw.ellipse(screen, (204, 242, 245), core, width=3)
                pygame.draw.circle(screen, (255, 224, 159), core.center, 7)
                pygame.draw.circle(screen, (238, 250, 244), core.center, 3)
            elif device.id in ("colossus-attractor", "colossus-repeller"):
                coil = (round(x), round(y))
                polarity = int(active)
                coil_colour = ((154, 179, 190), (111, 220, 255), (255, 180, 111))[polarity]
                pygame.draw.circle(screen, (18, 49, 66), coil, 28)
                pygame.draw.circle(screen, coil_colour, coil, 22, width=4)
                pygame.draw.circle(screen, coil_colour, coil, 13, width=2)
                symbol = ("○", "+", "−")[polarity]
                label = self.font.render(symbol, True, (245, 251, 237))
                screen.blit(label, (coil[0] - label.get_width() // 2, coil[1] - label.get_height() // 2))
            elif device.id == "observatory-mirror":
                mirror = pygame.Rect(round(x - 22), round(y - 22), 44, 44)
                pygame.draw.circle(screen, (22, 53, 69), mirror.center, 25)
                pygame.draw.circle(screen, (174, 193, 194), mirror.center, 19, width=4)
                angle = int(active) * math.pi / 4
                dx, dy = math.cos(angle) * 15, math.sin(angle) * 15
                pygame.draw.line(screen, (255, 239, 191), (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 4)
            elif device.id == "colossus-prism":
                prism = (round(x), round(y))
                pygame.draw.circle(screen, (15, 50, 67), prism, 25)
                colour = (150, 238, 248) if active else (106, 151, 174)
                pygame.draw.polygon(screen, colour, [
                    (prism[0], prism[1] - 20),
                    (prism[0] + 16, prism[1] - 2),
                    (prism[0] + 8, prism[1] + 18),
                    (prism[0] - 8, prism[1] + 18),
                    (prism[0] - 16, prism[1] - 2),
                ])
                pygame.draw.polygon(screen, (235, 250, 235), [
                    (prism[0], prism[1] - 20),
                    (prism[0], prism[1] + 18),
                    (prism[0] - 16, prism[1] - 2),
                ], width=2)
            elif device.id in ("engine-valve-a", "engine-valve-b"):
                wheel = (round(x), round(y))
                valve_on = bool(active)
                wheel_colour = (144, 235, 190) if valve_on else (181, 190, 185)
                pygame.draw.circle(screen, (18, 49, 66), wheel, 27)
                pygame.draw.circle(screen, wheel_colour, wheel, 20, width=4)
                pygame.draw.circle(screen, wheel_colour, wheel, 5)
                for spoke in range(4):
                    angle = spoke * math.pi / 2 + math.pi / 4
                    end = (round(x + math.cos(angle) * 17), round(y + math.sin(angle) * 17))
                    pygame.draw.line(screen, wheel_colour, wheel, end, 3)
            elif device.id in ("reservoir-gate", "west-current-gate", "east-waterwheel-gate"):
                gate = pygame.Rect(round(x - 25), round(y - 30), 50, 60)
                pygame.draw.rect(screen, (23, 45, 59), gate.inflate(12, 8), border_radius=5)
                pygame.draw.rect(screen, (151, 170, 174), gate, width=3, border_radius=4)
                gate_open = bool(active)
                for slat in range(4):
                    slat_x = gate.left + 8 + slat * 11
                    if gate_open:
                        pygame.draw.line(screen, (128, 222, 194), (slat_x, gate.top + 5), (slat_x + 4, gate.top + 14), 3)
                    else:
                        pygame.draw.line(screen, (205, 190, 155), (slat_x, gate.top + 5), (slat_x, gate.bottom - 5), 4)
                pygame.draw.circle(screen, (126, 238, 201) if gate_open else (206, 164, 113), gate.midbottom, 5)
            elif device.id == "archive-polarity-control":
                coil = (round(x), round(y))
                polarity = int(active)
                coil_colour = ((151, 181, 190), (111, 220, 255), (255, 180, 111))[polarity]
                pygame.draw.circle(screen, (18, 49, 66), coil, 28)
                pygame.draw.circle(screen, coil_colour, coil, 22, width=4)
                pygame.draw.circle(screen, coil_colour, coil, 13, width=2)
                symbol = ("○", "+", "−")[polarity]
                label = self.font.render(symbol, True, (245, 251, 237))
                screen.blit(label, (coil[0] - label.get_width() // 2, coil[1] - label.get_height() // 2))
            elif device.id == "archive-iron-relic":
                relic = pygame.Rect(round(x - 26), round(y - 19), 52, 38)
                pygame.draw.rect(screen, (29, 49, 64), relic.inflate(10, 8), border_radius=6)
                pygame.draw.rect(screen, (139, 158, 171), relic, border_radius=4)
                pygame.draw.rect(screen, (222, 232, 224), relic, width=2, border_radius=4)
                pygame.draw.rect(screen, (65, 87, 100), relic.inflate(-16, -14), border_radius=2)
                pygame.draw.circle(screen, (239, 209, 157), relic.center, 4)
            elif device.id == "archive-weight":
                block = pygame.Rect(round(x - 24), round(y - 19), 48, 38)
                pygame.draw.rect(screen, (38, 48, 56), block.inflate(8, 8), border_radius=4)
                pygame.draw.polygon(screen, (135, 145, 147), [
                    (block.left + 4, block.top + 4),
                    (block.right - 5, block.top),
                    (block.right, block.bottom - 6),
                    (block.left + 7, block.bottom),
                ])
                pygame.draw.rect(screen, (195, 205, 198), block, width=2, border_radius=3)
                for mark in (-10, 0, 10):
                    pygame.draw.line(screen, (85, 100, 103), (round(x + mark), block.top + 7), (round(x + mark + 3), block.bottom - 7), 2)
            elif device.id in ("archive-magnetic-cradle", "archive-cradle"):
                plate = pygame.Rect(round(x - 32), round(y - 15), 64, 30)
                pygame.draw.rect(screen, (26, 51, 65), plate.inflate(8, 8), border_radius=6)
                pygame.draw.rect(screen, (161, 185, 183), plate, width=3, border_radius=5)
                pygame.draw.arc(screen, (229, 204, 151), plate.inflate(-8, -5), math.pi, math.tau, 3)
                pygame.draw.line(screen, (229, 204, 151), (plate.left + 8, plate.centery), (plate.right - 8, plate.centery), 2)
            elif device.id == "forecourt-iron-relic":
                relic = pygame.Rect(round(x - 26), round(y - 19), 52, 38)
                pygame.draw.rect(screen, (37, 54, 65), relic.inflate(10, 8), border_radius=7)
                pygame.draw.rect(screen, (144, 163, 173), relic, border_radius=5)
                pygame.draw.rect(screen, (220, 228, 218), relic, width=2, border_radius=5)
                pygame.draw.circle(screen, (68, 96, 111), relic.center, 7)
                pygame.draw.circle(screen, (232, 220, 179), relic.center, 3)
            elif device.id == "sentinel-shield":
                shield = pygame.Rect(round(x - 32), round(y - 24), 64, 48)
                pygame.draw.rect(screen, (31, 51, 65), shield.inflate(8, 8), border_radius=5)
                pygame.draw.rect(screen, (134, 154, 165), shield, border_radius=4)
                pygame.draw.rect(screen, (224, 225, 209), shield, width=2, border_radius=4)
                pygame.draw.line(screen, (55, 80, 95), shield.midleft, shield.midright, 2)
            elif device.id in ("forecourt-mirror", "gallery-mirror", "court-mirror", "sentinel-deflector", "shore-mirror", "blue-mirror", "aurora-mirror", "prism-wheel", "sanctum-wheel"):
                mirror = pygame.Rect(round(x - 22), round(y - 22), 44, 44)
                pygame.draw.circle(screen, (22, 53, 69), mirror.center, 25)
                pygame.draw.circle(screen, (174, 193, 194), mirror.center, 19, width=4)
                orientation = int(active) if isinstance(active, int) else 0
                angle = orientation * math.pi / 4
                dx, dy = math.cos(angle) * 15, math.sin(angle) * 15
                pygame.draw.line(
                    screen, (255, 239, 191),
                    (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 4,
                )
            elif device.id == "garden-shell-weight":
                shell_rect = pygame.Rect(round(x - 24), round(y - 16), 48, 32)
                pygame.draw.ellipse(screen, (14, 54, 74), shell_rect.inflate(10, 8))
                pygame.draw.ellipse(screen, (218, 191, 151), shell_rect)
                pygame.draw.arc(screen, (255, 239, 207), shell_rect.inflate(-6, -4), math.pi, math.tau, 3)
                for rib in (-12, 0, 12):
                    pygame.draw.line(screen, (142, 106, 92), (round(x + rib * 0.65), round(y - 10)), (round(x + rib), round(y + 9)), 2)
                pygame.draw.circle(screen, (255, 249, 226), (round(x), round(y - 1)), 4)
            elif device.id == "tide-deflector":
                mirror = (round(x), round(y))
                pygame.draw.circle(screen, (19, 52, 62), mirror, 27)
                pygame.draw.circle(screen, (177, 225, 209) if active == 1 else (112, 157, 150), mirror, 21, width=3)
                angle = int(active) * math.pi / 4
                dx, dy = math.cos(angle) * 17, math.sin(angle) * 17
                pygame.draw.line(screen, (226, 255, 215), (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 6)
                label = self.small_font.render(f"ORIENT {int(active)}", True, (235, 250, 221))
                screen.blit(label, (round(x - label.get_width()/2), round(y + 32)))
            elif device.id == "root-seed-stone":
                stone = pygame.Rect(round(x - 26), round(y - 21), 52, 42)
                pygame.draw.rect(screen, (49, 80, 65), stone.inflate(10, 8), border_radius=8)
                pygame.draw.rect(screen, (143, 177, 119), stone, border_radius=6)
                pygame.draw.line(screen, (211, 232, 174), stone.topleft, stone.bottomright, 3)
                pygame.draw.line(screen, (211, 232, 174), stone.topright, stone.bottomleft, 2)
            elif device.id == "root-cradle":
                plate = pygame.Rect(round(x - 52), round(y - 16), 104, 32)
                pygame.draw.rect(screen, (24, 58, 50), plate.inflate(8, 8), border_radius=8)
                pygame.draw.rect(screen, (166, 230, 153) if active else (106, 148, 112), plate, width=3, border_radius=6)
                pygame.draw.arc(screen, (226, 245, 186), plate.inflate(-18, -8), math.pi, math.tau, 3)
            elif device.id == "kelp-fan":
                fan = (round(x), round(y))
                pygame.draw.circle(screen, (17, 58, 60), fan, 29)
                pygame.draw.circle(screen, (151, 221, 159) if active == 1 else (100, 145, 127), fan, 23, width=3)
                angle = int(active) * math.pi / 2
                for blade in range(3):
                    a = angle + blade * math.tau / 3
                    tip = (round(x + math.cos(a) * 19), round(y + math.sin(a) * 19))
                    pygame.draw.line(screen, (197, 242, 174), fan, tip, 6)
                label = self.small_font.render(f"ORIENT {int(active)}", True, (235, 250, 221))
                screen.blit(label, (round(x - label.get_width()/2), round(y + 34)))
            elif device.id == "heart-root-gate":
                gate = pygame.Rect(round(x - 30), round(y - 34), 60, 68)
                pygame.draw.rect(screen, (20, 54, 53), gate.inflate(12, 8), border_radius=18)
                pygame.draw.rect(screen, (190, 231, 150) if active else (106, 148, 112), gate, width=4, border_radius=16)
                for root in (-16, 0, 16):
                    pygame.draw.arc(screen, (225, 245, 180), gate.inflate(root, -10), math.pi, math.tau, 3)
            elif device.id in ("basalt-baffle-a", "basalt-baffle-b", "rift-vent"):
                mirror = (round(x), round(y))
                orientation = int(active) % 4
                pygame.draw.circle(screen, (19, 39, 68), mirror, 27)
                pygame.draw.circle(screen, (177, 190, 211), mirror, 21, width=3)
                angle = orientation * math.pi / 4
                dx, dy = math.cos(angle) * 17, math.sin(angle) * 17
                pygame.draw.line(screen, (191, 231, 245), (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 6)
                pygame.draw.circle(screen, (255, 239, 191), mirror, 4)
                position = self.small_font.render(str(orientation), True, (245, 248, 255))
                screen.blit(position, (round(x + 25), round(y - 30)))
            else:
                base = active_colours.get(device.id, (153, 191, 181)) if active else (117, 165, 172)
                pygame.draw.circle(screen, (13, 57, 73), (round(x), round(y)), 26)
                pygame.draw.circle(screen, base, (round(x), round(y)), 18, width=3)
                for petal in range(5):
                    angle = petal * math.tau / 5 - math.pi / 2
                    px = round(x + math.cos(angle) * 13)
                    py = round(y + math.sin(angle) * 13)
                    pygame.draw.circle(screen, base, (px, py), 5 if active else 4)
                pygame.draw.circle(screen, (255, 242, 210), (round(x), round(y)), 5)

            if game.puzzle.nearby and game.puzzle.nearby.id == device.id:
                label = self.small_font.render(device.label, True, (243, 252, 240))
                screen.blit(label, (round(x - label.get_width() / 2), round(y - 43)))
                prompt = self.small_font.render("E  INTERACT", True, (255, 224, 168))
                screen.blit(prompt, (round(x - prompt.get_width() / 2), round(y + 29)))


    def _draw_level_two_living_systems(self, screen: pygame.Surface, game: Game) -> None:
        if game.world.number != 2:
            return
        puzzle = game.puzzle
        camera = game.camera
        if puzzle.states.get("garden-flee-lamp", False):
            field = next(item for item in LEVEL_TWO_ECOSYSTEM_FIELDS if item["id"] == "garden-flee-lamp-field")
            field_x, field_y = field["center"]
            baffle = next((platform for platform in game.active_platforms if platform.id == "garden-flee-light-baffle"), None)
            if baffle is not None:
                far_top = (baffle.x + baffle.width, baffle.y)
                far_bottom = (baffle.x + baffle.width, baffle.y + baffle.height)
                def project_shadow(point):
                    dx, dy = point[0] - field_x, point[1] - field_y
                    distance = max(1e-9, math.hypot(dx, dy))
                    return (
                        field_x + dx / distance * field["radius"],
                        field_y + dy / distance * field["radius"],
                    )
                shadow_top, shadow_bottom = project_shadow(far_top), project_shadow(far_bottom)
                shadow_points = [
                    camera.world_to_screen(*point)
                    for point in (far_top, far_bottom, shadow_bottom, shadow_top)
                ]
                shadow_points = [(round(px), round(py)) for px, py in shadow_points]
                shadow_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                pygame.draw.polygon(shadow_surface, (3, 17, 31, 122), shadow_points)
                pygame.draw.lines(shadow_surface, (168, 220, 235, 185), True, shadow_points, 2)
                screen.blit(shadow_surface, (0, 0))
                shadow_label = self.small_font.render("OCCLUDED SHADOW", True, (215, 244, 255))
                label_world = ((far_top[0] + shadow_top[0]) / 2, (far_top[1] + shadow_top[1]) / 2 - 12)
                label_screen = camera.world_to_screen(*label_world)
                screen.blit(shadow_label, (round(label_screen[0] - shadow_label.get_width() / 2), round(label_screen[1])))
            field_sx, field_sy = camera.world_to_screen(field_x, field_y)
            radius = round(field["radius"])
            pygame.draw.circle(screen, (111, 211, 240), (round(field_sx), round(field_sy)), radius, width=2)
            for segment in range(24):
                start = math.tau * segment / 24
                end = start + math.tau / 48
                pygame.draw.arc(
                    screen, (166, 235, 250),
                    pygame.Rect(round(field_sx - radius), round(field_sy - radius), radius * 2, radius * 2),
                    start, end, 3,
                )
            label = self.small_font.render(
                "FLEE-LIGHT FIELD · SOLID GEOMETRY BLOCKS INFLUENCE", True, (205, 244, 255)
            )
            screen.blit(label, (round(field_sx - label.get_width() / 2), round(field_sy - radius - 22)))
        sx, sy = camera.world_to_screen(puzzle.school_x, puzzle.school_y)
        centre = (round(sx), round(sy))
        # A small luminous school follows the authored route or the diver's whistle.
        pygame.draw.circle(screen, (24, 67, 82), centre, 25)
        for index, offset in enumerate((-19, -7, 6, 18)):
            fish_x = centre[0] + offset
            fish_y = centre[1] + round(math.sin(game.elapsed_seconds * 3 + index) * 4)
            fish = pygame.Rect(fish_x - 8, fish_y - 4, 16, 8)
            pygame.draw.ellipse(screen, (113, 231, 220), fish)
            pygame.draw.polygon(screen, (113, 231, 220), [
                (fish.left + 2, fish.centery), (fish.left - 5, fish.top - 2),
                (fish.left - 5, fish.bottom + 2),
            ])
            pygame.draw.circle(screen, (244, 255, 218), (fish.right - 4, fish.centery - 1), 1)
        if puzzle.school_follow_seconds > 0:
            pygame.draw.circle(screen, (147, 245, 232), centre, 31, width=2)
        plate_world_x, plate_world_y = puzzle.garden_ecosystem_plate_position
        plate_x, plate_y = camera.world_to_screen(plate_world_x, plate_world_y)
        plate = pygame.Rect(round(plate_x - 62), round(plate_y - 20), 124, 40)
        pygame.draw.ellipse(screen, (20, 54, 72), plate)
        pygame.draw.ellipse(
            screen,
            (121, 237, 197) if puzzle.states["garden-ecosystem-plate"] else (100, 161, 174),
            plate,
            width=3,
        )
        for x, y, call, owner, remaining_seconds in puzzle.call_waves_seconds:
            wx, wy = camera.world_to_screen(x, y)
            duration_seconds = (
                puzzle.contact_response_wave_duration_seconds
                if call == "contact-response" else puzzle.call_wave_duration_seconds
            )
            radius = round(
                12 + (duration_seconds - remaining_seconds) * puzzle.call_wave_growth_per_second
            )
            colour = (
                (150, 236, 255) if call == "whistle"
                else (191, 181, 255) if call in ("contact", "contact-response")
                else (255, 220, 151)
            )
            pygame.draw.circle(screen, colour, (round(wx), round(wy)), radius, width=2)

    def _draw_custom_call_waves(self, screen: pygame.Surface, game: Game) -> None:
        """Render contact, whistle and pulse waves in data-driven custom levels."""
        if not game.is_custom or getattr(game, "accessibility", {}).get("reduced_motion", False):
            return
        for x, y, call, _owner, remaining in getattr(game.puzzle, "call_waves", ()):
            wx, wy = game.camera.world_to_screen(float(x), float(y))
            radius = round(12 + (720.0 - float(remaining)) / 22.0)
            colour = (
                (150, 236, 255) if call == "whistle"
                else (191, 181, 255) if call in ("contact", "contact-response")
                else (255, 220, 151)
            )
            pygame.draw.circle(screen, colour, (round(wx), round(wy)), radius, width=2)

    def _draw_custom_gravity_fields(self, screen: pygame.Surface, game: Game) -> None:
        """Show active attract/repel radii and their device gates in custom levels."""
        if not game.is_custom:
            return
        states = game.puzzle.states
        for field in game.gravity_fields:
            x, y = game.camera.world_to_screen(float(field["x"]), float(field["y"]))
            radius = round(float(field["radius"]))
            gate_id = field.get("gate_device")
            gate_active = gate_id is None or states.get(str(gate_id)) == field.get("gate_state", True)
            polarity_id = field.get("polarity_device")
            polarity = states.get(str(polarity_id)) if polarity_id else field.get("attract_state", 1)
            if not gate_active or (
                polarity_id is not None
                and polarity not in (field.get("attract_state", 1), field.get("repel_state", 2))
            ):
                colour = (120, 146, 160)
                label_text = "GRAVITY FIELD · INACTIVE"
            elif polarity == field.get("repel_state", 2):
                colour = (235, 155, 190)
                label_text = "REPULSE FIELD"
            else:
                colour = (155, 224, 192)
                label_text = "ATTRACT FIELD"
            centre = (round(x), round(y))
            pygame.draw.circle(screen, colour, centre, radius, width=2)
            stop_radius = round(float(field.get("stop_radius", 0.0)))
            if stop_radius > 0:
                pygame.draw.circle(screen, (205, 225, 228), centre, stop_radius, width=1)
            for segment in range(12):
                angle = math.tau * segment / 12
                inner = (round(x + math.cos(angle) * max(8, radius - 24)),
                         round(y + math.sin(angle) * max(8, radius - 24)))
                outer = (round(x + math.cos(angle) * (radius - 6)),
                         round(y + math.sin(angle) * (radius - 6)))
                pygame.draw.line(screen, colour, inner, outer, 2)
            label = self.small_font.render(label_text, True, colour)
            screen.blit(label, (round(x - label.get_width() / 2), round(y - radius - 20)))

    def _draw_custom_kelp_fields(self, screen: pygame.Surface, game: Game) -> None:
        """Show custom kelp growth, contact zones and linked device gates."""
        if not game.is_custom or not game.kelp_fields:
            return
        states = game.puzzle.states
        growth_by_id = getattr(game.puzzle, "kelp_growth", {})
        for field in game.kelp_fields:
            x, y = game.camera.world_to_screen(float(field["x"]), float(field["y"]))
            width, height = float(field["w"]), float(field["h"])
            rect = pygame.Rect(round(x), round(y), max(1, round(width)), max(1, round(height)))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            field_id = str(field["id"])
            growth = max(0.0, min(1.0, float(growth_by_id.get(field_id, 0.0))))
            gate_id = str(field["device_id"])
            active = states.get(gate_id) == field.get("active_value", True)
            colour = (105, 211, 166) if active else (117, 151, 165)
            grown_height = round(rect.height * (0.28 + growth * 0.72)) if growth > 0.05 else 0
            pygame.draw.rect(screen, (*colour, 18), rect, width=1, border_radius=5)
            if grown_height:
                grown = pygame.Rect(rect.left, rect.bottom - grown_height, rect.width, grown_height)
                overlay = pygame.Surface((max(1, grown.width), max(1, grown.height)), pygame.SRCALPHA)
                overlay.fill((*colour, 34 + round(64 * growth)))
                screen.blit(overlay, grown.topleft)
                pygame.draw.rect(screen, colour, grown, width=1, border_radius=4)
            threshold = float(field.get("gate_threshold", 0.94))
            label_text = f"KELP {round(growth * 100)}%" + (" · GATE" if field.get("gate") is not None and growth >= threshold else "")
            label = self.small_font.render(label_text, True, colour)
            screen.blit(label, (rect.left + 5, max(0, rect.top - 17)))

    def _draw_custom_current_zones(self, screen: pygame.Surface, game: Game) -> None:
        """Render custom current corridors with visible state-gate status."""
        if not game.is_custom:
            return
        states = game.puzzle.states
        for zone in game.current_zones:
            x, y = game.camera.world_to_screen(float(zone["x"]), float(zone["y"]))
            rect = pygame.Rect(round(x), round(y), round(float(zone["w"])), round(float(zone["h"])))
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            active = all(
                states.get(str(requirement["id"])) == requirement.get("state", True)
                for requirement in zone.get("requires", ())
            )
            colour = (109, 217, 202) if active else (112, 145, 162)
            overlay = pygame.Surface((max(1, rect.width), max(1, rect.height)), pygame.SRCALPHA)
            overlay.fill((*colour, 23 if active else 8))
            screen.blit(overlay, rect.topleft)
            pygame.draw.rect(screen, colour, rect, width=2 if active else 1, border_radius=7)
            vx, vy = float(zone["flow_x"]), float(zone["flow_y"])
            magnitude = math.hypot(vx, vy) or 1.0
            ux, uy = vx / magnitude, vy / magnitude
            for index in range(4):
                cx = rect.left + (index + 1) * rect.width / 5
                cy = rect.centery
                tip = (round(cx + ux * 18), round(cy + uy * 18))
                start = (round(cx), round(cy))
                pygame.draw.line(screen, colour, start, tip, 2)
                pygame.draw.line(screen, colour, tip,
                                 (round(tip[0] - ux * 7 - uy * 4),
                                  round(tip[1] - uy * 7 + ux * 4)), 2)
                pygame.draw.line(screen, colour, tip,
                                 (round(tip[0] - ux * 7 + uy * 4),
                                  round(tip[1] - uy * 7 - ux * 4)), 2)
            label = self.small_font.render("CURRENT" if active else "CURRENT SEALED", True, colour)
            screen.blit(label, (rect.left + 6, rect.top + 4))

    def _draw_custom_moving_platforms(self, screen: pygame.Surface, game: Game) -> None:
        """Render custom floe bodies, their basin water and destination moorings."""
        moving = getattr(game, "custom_moving_platforms", None)
        if moving is None:
            return
        for definition in moving.definitions:
            object_id = str(definition["id"])
            x, y = moving.transform(object_id)
            width, height = float(definition["w"]), float(definition["h"])
            left, top = x - width / 2, y - height / 2
            sx, sy = game.camera.world_to_screen(left, top)
            rect = pygame.Rect(round(sx), round(sy), round(width), round(height))
            water = definition.get("water")
            if isinstance(water, dict):
                basin_x, basin_y = float(water["x"]), float(water["y"])
                basin_w, basin_h = float(water["w"]), float(water["h"])
                bx, by = game.camera.world_to_screen(basin_x, basin_y)
                basin = pygame.Rect(round(bx), round(by), round(basin_w), round(basin_h))
                if basin.right >= 0 and basin.left <= self.width and basin.bottom >= 0 and basin.top <= self.height:
                    surface = moving.water_surfaces.get(object_id, float(water["surface_y"]))
                    _, surface_y = game.camera.world_to_screen(basin_x, surface)
                    fill_top = max(basin.top, round(surface_y))
                    if fill_top < basin.bottom:
                        overlay = pygame.Surface((max(1, basin.width), max(1, basin.bottom - fill_top)), pygame.SRCALPHA)
                        overlay.fill((59, 168, 202, 25))
                        screen.blit(overlay, (basin.left, fill_top))
                    pygame.draw.rect(screen, (79, 181, 202), basin, width=1, border_radius=9)
                    pygame.draw.line(screen, (114, 223, 224),
                                     (basin.left, round(surface_y)), (basin.right, round(surface_y)), 2)
            if rect.right < 0 or rect.left > self.width or rect.bottom < 0 or rect.top > self.height:
                continue
            pygame.draw.rect(screen, (83, 133, 166), rect, border_radius=9)
            pygame.draw.rect(screen, (205, 237, 247), rect, width=2, border_radius=9)
            pygame.draw.line(screen, (235, 250, 255), (rect.left + 8, rect.top + 8),
                             (rect.right - 8, rect.top + 8), 2)
            pygame.draw.line(screen, (138, 197, 216), (rect.left + 12, rect.centery),
                             (rect.right - 12, rect.centery), 1)
            target_x = float(definition["target_x"])
            target_y = float(definition["y"]) + height / 2
            tx, ty = game.camera.world_to_screen(target_x, target_y)
            mooring = pygame.Rect(round(tx - 8), round(ty - 8), 16, 16)
            pygame.draw.rect(screen, (199, 236, 190), mooring, width=2, border_radius=4)
            docked = abs(x - target_x) <= float(definition.get("mooring_radius", 12.0))
            label = self.small_font.render("MORED" if docked else "FLOE", True,
                                            (215, 246, 202) if docked else (219, 239, 248))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top - 18))

    def _draw_custom_school(self, screen: pygame.Surface, game: Game) -> None:
        """Render the imported glowfish school in a custom level."""
        puzzle = game.puzzle
        school = getattr(puzzle, "school_config", None)
        if not game.is_custom or not isinstance(school, dict) or not school:
            return
        x, y = game.camera.world_to_screen(puzzle.school_x, puzzle.school_y)
        centre_x, centre_y = round(x), round(y)
        count = max(1, min(12, int(school.get("member_count", 5))))
        offsets = school.get("member_offsets", ())
        if not offsets:
            offsets = [((index - (count - 1) / 2) * 9.0) for index in range(count)]
        for index in range(count):
            offset = float(offsets[index % len(offsets)])
            phase = game.elapsed_seconds * 2.8 + index * 0.7
            fish_x = centre_x + round(offset + math.sin(phase) * 3)
            fish_y = centre_y + round(math.cos(phase) * 5)
            fish = pygame.Rect(fish_x - 8, fish_y - 4, 16, 8)
            pygame.draw.ellipse(screen, (110, 228, 213), fish)
            pygame.draw.polygon(screen, (110, 228, 213), [
                (fish.left + 1, fish.centery), (fish.left - 5, fish.top - 2),
                (fish.left - 5, fish.bottom + 2),
            ])
            pygame.draw.circle(screen, (242, 255, 222), (fish.right - 4, fish.centery - 1), 1)
        if puzzle.school_follow_remaining > 0:
            pygame.draw.circle(screen, (163, 247, 235), (centre_x, centre_y), 34, width=2)
        label = self.small_font.render("GLOWFISH SCHOOL", True, (201, 252, 240))
        screen.blit(label, (centre_x - label.get_width() // 2, centre_y - 31))

    def _draw_authored_school(self, screen: pygame.Surface, game: Game) -> None:
        """Render campaign/Echo school actors backed by the shared anchor runtime."""
        school = getattr(game.puzzle, "school_actor", None)
        if school is None:
            return
        x, y = game.camera.world_to_screen(school.x, school.y)
        cx, cy = round(x), round(y)
        pygame.draw.circle(screen, (24, 67, 82), (cx, cy), 21)
        for index, offset in enumerate((-19, -10, 0, 10, 19)):
            phase = game.elapsed_seconds * 2.8 + index * 0.7
            fish_x = cx + offset + round(math.sin(phase) * 3)
            fish_y = cy + round(math.cos(phase) * 5)
            fish = pygame.Rect(fish_x - 8, fish_y - 4, 16, 8)
            pygame.draw.ellipse(screen, (113, 231, 220), fish)
            pygame.draw.polygon(screen, (113, 231, 220), [
                (fish.left + 1, fish.centery),
                (fish.left - 5, fish.top - 2),
                (fish.left - 5, fish.bottom + 2),
            ])
            pygame.draw.circle(screen, (244, 255, 218), (fish.right - 4, fish.centery - 1), 1)

    def _draw_custom_predator_prey(self, screen: pygame.Surface, game: Game) -> None:
        """Render active custom-level creature actors and lifecycle states."""
        if not game.is_custom:
            return
        runtime = getattr(game.puzzle, "predator_prey_runtime", None)
        if runtime is None:
            return
        for actor in runtime.roster:
            species = runtime.species_registry.get(str(actor.get("species_id")))
            if species is None:
                continue
            x, y = game.camera.world_to_screen(float(actor["x"]), float(actor["y"]))
            centre = (round(x), round(y))
            role = species.ecosystem_role
            if not actor.get("active", True):
                pygame.draw.circle(screen, (135, 151, 164), centre, 8, width=2)
                continue
            if role == "predator":
                pygame.draw.polygon(screen, (245, 147, 124), [
                    (centre[0] + 10, centre[1]),
                    (centre[0] - 8, centre[1] - 7),
                    (centre[0] - 8, centre[1] + 7),
                ])
            elif role == "prey":
                pygame.draw.ellipse(screen, (133, 230, 215), pygame.Rect(centre[0] - 8, centre[1] - 5, 16, 10))
                pygame.draw.polygon(screen, (133, 230, 215), [
                    (centre[0] - 6, centre[1]), (centre[0] - 13, centre[1] - 4),
                    (centre[0] - 13, centre[1] + 4),
                ])
            else:
                pygame.draw.circle(screen, (191, 207, 220), centre, 6)
            if actor.get("protected") or actor.get("huntable") is False:
                pygame.draw.circle(screen, (242, 238, 177), centre, 12, 1)

    def _draw_custom_companion(self, screen: pygame.Surface, game: Game) -> None:
        """Render the optional companion configured by a custom-level objective."""
        puzzle = game.puzzle
        if not game.is_custom or not getattr(puzzle, "companion_enabled", False):
            return
        x, y = game.camera.world_to_screen(puzzle.companion_x, puzzle.companion_y)
        centre = (round(x), round(y))
        glow = (165, 255, 189) if puzzle.companion_mode == "assist" else (196, 184, 255)
        pygame.draw.circle(screen, (36, 54, 76), centre, 18)
        pygame.draw.ellipse(screen, glow, pygame.Rect(centre[0]-13, centre[1]-9, 26, 18))
        pygame.draw.circle(screen, (255, 255, 224), (centre[0]+5, centre[1]-3), 3)
        label_text = str(puzzle.companion_config.get("name", "COMPANION")).upper()
        label = self.small_font.render(f"{label_text} · {puzzle.companion_mode.upper()}", True, (245, 238, 210))
        screen.blit(label, (centre[0]-label.get_width()//2, centre[1]-31))

    def _draw_level_ten_living_systems(self, screen: pygame.Surface, game: Game) -> None:
        """Render growing kelp, its companion and the two authored root anchors."""
        if game.world.number != 10:
            return
        from .level_ten import LEVEL_TEN_ANCHORS, LEVEL_TEN_FIELDS

        puzzle = game.puzzle
        camera = game.camera
        for field in LEVEL_TEN_FIELDS:
            growth = puzzle.fields[field.id]
            if growth <= 0.02:
                continue
            height = round(field.height * (0.28 + growth * 0.72))
            x, y = camera.world_to_screen(field.x, field.y + field.height - height)
            rect = pygame.Rect(round(x), round(y), round(field.width), height)
            alpha = max(45, min(190, round(75 + growth * 100)))
            layer = pygame.Surface(rect.size, pygame.SRCALPHA)
            layer.fill((83, 184, 112, alpha))
            screen.blit(layer, rect.topleft)
            pygame.draw.rect(screen, (159, 226, 151), rect, width=2, border_radius=8)
            for strand in range(3):
                sx = rect.left + round((strand + 1) * rect.width / 4)
                sway = round(math.sin(game.elapsed_seconds * 2.4 + strand) * 7)
                pygame.draw.line(screen, (190, 241, 161), (sx, rect.bottom), (sx + sway, rect.top), 2)
            if field.gate and puzzle.gate_blocked(field.id):
                gx, gy, gw, gh = field.gate
                sx, sy = camera.world_to_screen(gx, gy)
                gate = pygame.Rect(round(sx), round(sy), round(gw), round(gh))
                pygame.draw.rect(screen, (127, 210, 135), gate, border_radius=5)
                pygame.draw.rect(screen, (215, 248, 180), gate, width=2, border_radius=5)

        from .level_ten import LEVEL_TEN_CURRENTS
        for current in LEVEL_TEN_CURRENTS:
            if puzzle.states[current.device_id] != current.active_value:
                continue
            left, top = camera.world_to_screen(current.x, current.y + current.height / 2)
            right, _ = camera.world_to_screen(current.x + current.width, current.y + current.height / 2)
            start_x, end_x = max(0, round(left)), min(self.width, round(right))
            if end_x <= start_x:
                continue
            y = round(top)
            for arrow_x in range(start_x + 24, end_x, 72):
                pygame.draw.line(screen, (117, 230, 184), (arrow_x, y), (arrow_x + 25, y), 2)
                pygame.draw.line(screen, (117, 230, 184), (arrow_x + 25, y), (arrow_x + 17, y - 6), 2)
                pygame.draw.line(screen, (117, 230, 184), (arrow_x + 25, y), (arrow_x + 17, y + 6), 2)

        for anchor in LEVEL_TEN_ANCHORS:
            x, y = camera.world_to_screen(anchor.x, anchor.y)
            centre = (round(x), round(y))
            held = puzzle.anchor_held is not None and puzzle.anchor_held.id == anchor.id
            pygame.draw.circle(screen, (24, 66, 60), centre, 19)
            pygame.draw.circle(screen, (197, 239, 154) if held else (119, 193, 145), centre, 13, width=3)
            pygame.draw.circle(screen, (225, 251, 194), centre, 5)
            pygame.draw.arc(screen, (173, 224, 154), pygame.Rect(round(x-28), round(y-28), 56, 56), math.pi, math.tau, 3)

        sx, sy = camera.world_to_screen(puzzle.companion_x, puzzle.companion_y)
        centre = (round(sx), round(sy))
        glow = (165, 255, 189) if puzzle.companion_mode == "assist" else (130, 224, 183)
        pygame.draw.circle(screen, (18, 68, 61), centre, 19)
        pygame.draw.ellipse(screen, glow, pygame.Rect(centre[0]-13, centre[1]-9, 26, 18))
        pygame.draw.circle(screen, (235, 255, 211), (centre[0]+5, centre[1]-3), 3)
        pygame.draw.circle(screen, (235, 255, 211), (centre[0]-5, centre[1]-3), 3)
        mode = self.small_font.render(f"KELP SPRITE · {puzzle.companion_mode.upper()}", True, (226, 255, 220))
        screen.blit(mode, (centre[0]-mode.get_width()//2, centre[1]-31))

    def _draw_level_eleven_living_systems(self, screen: pygame.Surface, game: Game) -> None:
        """Render the glowfish school, spore sprite, anchor and conditional crosswind."""
        if game.world.number != 11:
            return
        from .level_eleven import GARDEN_ANCHORS, GARDEN_CURRENT

        puzzle = game.puzzle
        camera = game.camera
        if puzzle.states["crosswind-fan"] == 1:
            left, top = camera.world_to_screen(GARDEN_CURRENT.x, GARDEN_CURRENT.y + GARDEN_CURRENT.height / 2)
            right, _ = camera.world_to_screen(GARDEN_CURRENT.x + GARDEN_CURRENT.width, GARDEN_CURRENT.y + GARDEN_CURRENT.height / 2)
            for arrow_x in range(max(0, round(left) + 24), min(self.width, round(right)), 76):
                y = round(top)
                pygame.draw.line(screen, (177, 248, 174), (arrow_x, y), (arrow_x + 28, y), 2)
                pygame.draw.line(screen, (177, 248, 174), (arrow_x + 28, y), (arrow_x + 19, y - 6), 2)
                pygame.draw.line(screen, (177, 248, 174), (arrow_x + 28, y), (arrow_x + 19, y + 6), 2)

        for anchor in GARDEN_ANCHORS:
            x, y = camera.world_to_screen(anchor.x, anchor.y)
            centre = (round(x), round(y))
            held = puzzle.anchor_held is not None and puzzle.anchor_held.id == anchor.id
            pygame.draw.circle(screen, (38, 64, 49), centre, 19)
            pygame.draw.circle(screen, (220, 247, 151) if held else (142, 205, 119), centre, 13, width=3)
            pygame.draw.circle(screen, (246, 255, 197), centre, 5)

        sx, sy = camera.world_to_screen(puzzle.school_x, puzzle.school_y)
        school_centre = (round(sx), round(sy))
        pygame.draw.circle(screen, (24, 72, 81), school_centre, 18)
        for offset in (-9, 0, 9):
            pygame.draw.ellipse(screen, (120, 236, 215), pygame.Rect(school_centre[0] + offset - 7, school_centre[1] - 4, 13, 8))
        pygame.draw.circle(screen, (239, 255, 206), (school_centre[0] + 8, school_centre[1] - 3), 2)

        cx, cy = camera.world_to_screen(puzzle.companion_x, puzzle.companion_y)
        companion_centre = (round(cx), round(cy))
        glow = (245, 220, 145) if puzzle.companion_mode == "assist" else (196, 184, 255)
        pygame.draw.circle(screen, (45, 54, 80), companion_centre, 18)
        pygame.draw.ellipse(screen, glow, pygame.Rect(companion_centre[0] - 13, companion_centre[1] - 9, 26, 18))
        pygame.draw.circle(screen, (255, 255, 224), (companion_centre[0] + 5, companion_centre[1] - 3), 3)
        label = self.small_font.render(f"SPORE SPRITE · {puzzle.companion_mode.upper()}", True, (245, 238, 210))
        screen.blit(label, (companion_centre[0] - label.get_width() // 2, companion_centre[1] - 31))

    def _draw_level_twelve_living_systems(self, screen: pygame.Surface, game: Game) -> None:
        """Render the cathedral sprite, root anchors and the two conditional currents."""
        if game.world.number != 12:
            return
        from .level_twelve import CATHEDRAL_ANCHORS, CATHEDRAL_CURRENTS

        puzzle = game.puzzle
        camera = game.camera
        for current in CATHEDRAL_CURRENTS:
            if not puzzle.states[current.device_id]:
                continue
            left, top = camera.world_to_screen(current.x, current.y + current.height / 2)
            right, _ = camera.world_to_screen(current.x + current.width, current.y + current.height / 2)
            for arrow_x in range(max(0, round(left) + 22), min(self.width, round(right)), 76):
                y = round(top)
                tip = arrow_x + 25
                pygame.draw.line(screen, (177, 248, 174), (arrow_x, y), (tip, y), 2)
                pygame.draw.line(screen, (177, 248, 174), (tip, y), (tip - 8, y - 6), 2)
                pygame.draw.line(screen, (177, 248, 174), (tip, y), (tip - 8, y + 6), 2)

        for anchor in CATHEDRAL_ANCHORS:
            x, y = camera.world_to_screen(anchor.x, anchor.y)
            centre = (round(x), round(y))
            held = puzzle.anchor_held is not None and puzzle.anchor_held.id == anchor.id
            pygame.draw.circle(screen, (35, 62, 49), centre, 19)
            pygame.draw.circle(screen, (224, 247, 158) if held else (142, 205, 119), centre, 13, width=3)
            pygame.draw.circle(screen, (246, 255, 197), centre, 5)

        cx, cy = camera.world_to_screen(puzzle.companion_x, puzzle.companion_y)
        centre = (round(cx), round(cy))
        glow = (245, 220, 145) if puzzle.companion_mode == "assist" else (196, 184, 255)
        pygame.draw.circle(screen, (45, 54, 80), centre, 18)
        pygame.draw.ellipse(screen, glow, pygame.Rect(centre[0] - 13, centre[1] - 9, 26, 18))
        pygame.draw.circle(screen, (255, 255, 224), (centre[0] + 5, centre[1] - 3), 3)
        label = self.small_font.render(f"KELP SPRITE · {puzzle.companion_mode.upper()}", True, (245, 238, 210))
        screen.blit(label, (centre[0] - label.get_width() // 2, centre[1] - 31))

    def _draw_level_thirteen_air_holes(self, screen: pygame.Surface, game: Game) -> None:
        """Show the five authored under-ice breathing holes and current air reserve."""
        if game.world.number != 13:
            return
        from .level_thirteen import BREATH_HOLES

        for index, (x, y, width, height) in enumerate(BREATH_HOLES, start=1):
            sx, sy = game.camera.world_to_screen(x, y)
            rect = pygame.Rect(round(sx), round(sy), round(width), round(height))
            pygame.draw.ellipse(screen, (13, 61, 93), rect)
            pygame.draw.ellipse(screen, (171, 235, 255), rect, width=3)
            pygame.draw.ellipse(screen, (227, 250, 255), rect.inflate(-18, -18), width=1)
            label = self.small_font.render(f"AIR {index}", True, (235, 252, 255))
            screen.blit(label, (rect.centerx - label.get_width() // 2, rect.top + 8))

    def _draw_projectiles(self, screen: pygame.Surface, game: Game) -> None:
        for projectile in game.projectiles:
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            pygame.draw.circle(
                screen, (99, 242, 231), (round(x), round(y)), round(projectile.radius + 3)
            )
            pygame.draw.circle(
                screen, (238, 255, 250), (round(x), round(y)), round(projectile.radius)
            )

        for projectile in game.walkers.projectiles:
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            colour = getattr(projectile, "colour", (255, 111, 111))
            pygame.draw.circle(
                screen, colour, (round(x), round(y)), round(projectile.radius + 2)
            )
            pygame.draw.circle(
                screen, (245, 255, 255), (round(x - 1), round(y - 1)),
                max(1, round(projectile.radius * 0.45)),
            )

        bonus_projectiles = game.bonus_encounter.projectiles if game.is_bonus and game.bonus_encounter else ()
        for projectile in (*game.bosses.projectiles, *bonus_projectiles):
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            pygame.draw.circle(
                screen, projectile.colour,
                (round(x), round(y)),
                round(projectile.radius + 4),
            )
            pygame.draw.circle(
                screen, (255, 249, 235),
                (round(x - 1), round(y - 1)),
                max(2, round(projectile.radius * 0.55)),
            )

    def _draw_enemies(self, screen: pygame.Surface, game: Game) -> None:
        for enemy in game.walkers.living():
            if self.enemy_sprites.draw(screen, enemy, game.camera.x, game.camera.y):
                continue
            warning = self.small_font.render(
                f"{enemy.type.upper()} SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(
                warning,
                (round(enemy.x - game.camera.x), round(enemy.y - game.camera.y - 16)),
            )

    def _draw_bonus_puzzle(self, screen: pygame.Surface, game: Game) -> None:
        """Render the active Echo stage's authored devices and moving props."""
        puzzle, camera = game.puzzle, game.camera
        for device in puzzle.devices:
            if device.hidden and device.id not in puzzle.revealed:
                continue
            x, y = camera.world_to_screen(device.x, device.y)
            centre = (round(x), round(y))
            value = puzzle.states.get(device.id, False)
            active = bool(value)
            colour = (255, 190, 132) if active else (117, 177, 190)
            if device.id in puzzle.objects:
                obj = puzzle.objects[device.id]
                width, height = int(obj.get("w", 48)), int(obj.get("h", 38))
                rect = pygame.Rect(centre[0]-width//2, centre[1]-height//2, width, height)
                pygame.draw.rect(screen, (24, 53, 78), rect, border_radius=8)
                pygame.draw.rect(screen, colour, rect, width=4, border_radius=8)
            elif "cradle" in device.id:
                rect = pygame.Rect(centre[0]-52, centre[1]-25, 104, 50)
                pygame.draw.rect(screen, (20, 49, 66), rect, border_radius=6)
                pygame.draw.rect(screen, colour, rect, width=3, border_radius=6)
            elif "mirror" in device.id:
                pygame.draw.circle(screen, (22, 53, 69), centre, 25)
                pygame.draw.circle(screen, colour, centre, 19, width=4)
                angle = int(value) * math.pi / 4
                pygame.draw.line(screen, (255, 239, 191),
                    (round(x-math.cos(angle)*15), round(y-math.sin(angle)*15)),
                    (round(x+math.cos(angle)*15), round(y+math.sin(angle)*15)), 4)
            elif "anchor" in device.id:
                pygame.draw.circle(screen, (18, 49, 66), centre, 27)
                pygame.draw.circle(screen, colour, centre, 21, width=4)
                sign = ("○", "+", "−")[int(value) % 3] if isinstance(value, int) else "○"
                label = self.font.render(sign, True, (245, 251, 237))
                screen.blit(label, (centre[0]-label.get_width()//2, centre[1]-label.get_height()//2))
            elif "prism" in device.id or "receiver" in device.id:
                pygame.draw.polygon(screen, colour, [(centre[0], centre[1]-22),
                    (centre[0]+17, centre[1]), (centre[0], centre[1]+22),
                    (centre[0]-17, centre[1])], width=4)
            elif "vane" in device.id or "switch" in device.id or "drum" in device.id:
                pygame.draw.circle(screen, (24, 55, 70), centre, 22)
                pygame.draw.circle(screen, colour, centre, 17, width=3)
                for angle in (0, math.pi/2, math.pi, math.pi*1.5):
                    pygame.draw.line(screen, colour, centre,
                        (round(x+math.cos(angle)*15), round(y+math.sin(angle)*15)), 3)
            else:
                pygame.draw.circle(screen, (24, 53, 78), centre, 19)
                pygame.draw.circle(screen, colour, centre, 13, width=4)
                pygame.draw.circle(screen, (244, 255, 247), centre, 4)
            label = self.small_font.render(device.id.replace("-", " ").upper(), True, (226, 245, 237))
            screen.blit(label, (centre[0]-label.get_width()//2, centre[1]+29))
        if puzzle.index == 3:
            label = "VOID TIDE · PULL" if puzzle.phase_active else "VOID TIDE · STILL"
            colour = (255, 191, 224) if puzzle.phase_active else (173, 206, 232)
            phase = self.small_font.render(label, True, colour)
            screen.blit(phase, (self.width//2-phase.get_width()//2, 128))
        elif puzzle.index == 6:
            label = "PRESSURE PULSE · SURGE" if puzzle.phase_active else "PRESSURE PULSE · SETTLE"
            colour = (126, 255, 226) if puzzle.phase_active else (173, 206, 232)
            phase = self.small_font.render(label, True, colour)
            screen.blit(phase, (self.width//2-phase.get_width()//2, 128))

    def _draw_boss(self, screen: pygame.Surface, game: Game) -> None:
        if game.is_bonus:
            encounter = game.bonus_encounter
            if encounter is None:
                return
            boss = encounter.boss
            boss_name, boss_id = boss.defn["name"], boss.id
            boss_health, boss_max = boss.health, boss.max_health
        else:
            boss = game.bosses.boss
            if boss is None:
                return
            boss_name, boss_id = boss.name, boss.id
            boss_health, boss_max = boss.health, boss.max_health

        if not self.boss_sprites.draw(screen, boss, game.camera.x, game.camera.y):
            warning = self.small_font.render(
                f"{boss_id.upper()} SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(
                warning,
                (round(boss.x - game.camera.x), round(boss.y - game.camera.y - 22)),
            )

        if game.is_bonus and boss.bonus:
            if game.bonus_stage == 2:
                for marker in boss.bonus.get("markers", ()):
                    if marker.get("done"):
                        continue
                    mx, my = game.camera.world_to_screen(marker["x"], marker["y"])
                    pygame.draw.circle(screen, (255, 215, 150), (round(mx), round(my)), 18, width=2)
                    pygame.draw.circle(screen, (255, 244, 215), (round(mx), round(my)), 4)
            elif game.bonus_stage == 3:
                decoy = boss.bonus.get("decoy")
                if decoy:
                    dx, dy = game.camera.world_to_screen(decoy["x"], decoy["y"])
                    pygame.draw.circle(screen, (207, 151, 244), (round(dx), round(dy)), 34, width=2)
                    pygame.draw.circle(screen, (238, 215, 255), (round(dx), round(dy)), 7)
            elif game.bonus_stage == 4:
                for pod in boss.bonus.get("pods", ()):
                    px, py = game.camera.world_to_screen(pod["x"], pod["y"])
                    centre = (round(px), round(py))
                    pygame.draw.circle(screen, (37, 73, 52), centre, 22)
                    pygame.draw.circle(screen, (181, 244, 123), centre, 18, width=3)
                    pygame.draw.circle(screen, (244, 255, 203), centre, 5)
                    hp = self.small_font.render(str(pod["hp"]), True, (255, 255, 226))
                    screen.blit(hp, (centre[0]-hp.get_width()//2, centre[1]-hp.get_height()//2))
            elif game.bonus_stage == 5:
                angle = float(boss.bonus.get("angle", -math.pi / 2))
                cx, cy = game.camera.world_to_screen(boss.x + boss.w / 2, boss.y + boss.h / 2)
                end = (round(cx + math.cos(angle) * 92), round(cy + math.sin(angle) * 92))
                pygame.draw.line(screen, (190, 242, 255), (round(cx), round(cy)), end, 8)
                pygame.draw.circle(screen, (236, 252, 255), end, 10)
                if boss.bonus.get("flash", 0) > 0:
                    pygame.draw.circle(screen, (230, 250, 255), (round(cx), round(cy)), 74, width=3)
            elif game.bonus_stage == 6:
                for mine in boss.bonus.get("mines", ()):
                    if mine.get("gone"):
                        continue
                    mx, my = game.camera.world_to_screen(mine["x"], mine["y"])
                    pygame.draw.circle(screen, (22, 57, 72), (round(mx), round(my)), 12)
                    pygame.draw.circle(screen, (102, 255, 227), (round(mx), round(my)), 9, width=3)
                    pygame.draw.line(screen, (198, 255, 243), (round(mx-5), round(my)), (round(mx+5), round(my)), 2)
            elif game.bonus_stage == 7:
                state = boss.bonus
                sequence = state.get("seq", ())
                expected = sequence[state.get("prog", 0)] if state.get("mode") == "input" and state.get("prog", 0) < len(sequence) else None
                shown = sequence[min(len(sequence)-1, int(state.get("timer", 0) / 0.8))] if state.get("mode") == "show" and sequence else None
                for index, rune in enumerate(state.get("runes", ())):
                    rx, ry = game.camera.world_to_screen(rune["x"], rune["y"])
                    centre = (round(rx), round(ry))
                    colour = (255, 246, 205) if rune.get("flash", 0) > 0 else (196, 173, 255)
                    pygame.draw.circle(screen, (31, 39, 77), centre, 25)
                    pygame.draw.circle(screen, colour, centre, 21, width=4)
                    if index == expected or index == shown:
                        pygame.draw.circle(screen, (255, 221, 130), centre, 30, width=3)
                    glyph = self.font.render(str(index + 1), True, (246, 245, 255))
                    screen.blit(glyph, (centre[0]-glyph.get_width()//2, centre[1]-glyph.get_height()//2))
        bar_width = 250
        bar_height = 13
        bar_x = self.width - bar_width - 24
        bar_y = 56
        pygame.draw.rect(
            screen, (9, 34, 52),
            pygame.Rect(bar_x - 8, bar_y - 19, bar_width + 16, 49),
            border_radius=8,
        )
        label = self.small_font.render(
            f"{boss_name}  ·  PHASE {boss.phase}",
            True,
            (250, 244, 224),
        )
        screen.blit(label, (bar_x, bar_y - 16))
        pygame.draw.rect(
            screen, (52, 70, 83),
            pygame.Rect(bar_x, bar_y, bar_width, bar_height),
            border_radius=6,
        )
        ratio = max(0.0, min(1.0, boss_health / boss_max))
        if ratio > 0:
            pygame.draw.rect(
                screen, (232, 101, 82),
                pygame.Rect(bar_x, bar_y, round(bar_width * ratio), bar_height),
                border_radius=6,
            )
        if game.is_bonus:
            hud = game.bonus_encounter.hud()
            hint, colour_hex = hud if hud else ("ECHO GUARDIAN", "#ffe39a")
            hint_colour = tuple(int(colour_hex.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
        else:
            vulnerable = game.puzzle.is_boss_vulnerable() if hasattr(game.puzzle, "is_boss_vulnerable") else True
            if game.world.number == 18:
                if vulnerable:
                    hint = "PRESSURE CORE EXPOSED — FIRE!"
                elif game.puzzle.boss_station_cooldown_seconds > 0:
                    hint = "PRESSURE STATION RECHARGING"
                elif game.puzzle.boss_station_ready:
                    hint = "ACTIVATE THE PRESSURE CORE STATION"
                else:
                    hint = "WAIT FOR HADAL SOVEREIGN RECOVERY"
            elif game.world.number == 6:
                hint = ""
            else:
                hint = "CORE EXPOSED — FIRE!" if vulnerable else "BOSS SHIELDED — PRESS Q FOR SONAR"
            hint_colour = (255, 236, 166) if vulnerable else (177, 220, 236)
        hint_surface = self.small_font.render(hint, True, hint_colour)
        screen.blit(hint_surface, (bar_x, bar_y + 19))

        level_six_status = level_six_boss_status(game)
        if level_six_status is not None:
            status_text, exposed, _remaining = level_six_status
            status_colour = (255, 246, 190) if exposed else (202, 224, 238)
            status_font = self._font(30 if exposed else 25)
            status_surface = status_font.render(status_text, True, status_colour)
            panel = pygame.Rect(0, 0, status_surface.get_width() + 34, status_surface.get_height() + 20)
            panel.center = (self.width // 2, 112)
            pygame.draw.rect(screen, (5, 28, 48), panel, border_radius=9)
            pygame.draw.rect(screen, (255, 213, 105) if exposed else (92, 170, 197), panel, width=3, border_radius=9)
            screen.blit(status_surface, (panel.centerx - status_surface.get_width() // 2,
                                         panel.centery - status_surface.get_height() // 2))
            if exposed:
                boss_screen_x, boss_screen_y = game.camera.world_to_screen(boss.x, boss.y)
                boss_rect = pygame.Rect(round(boss_screen_x) - 9, round(boss_screen_y) - 9,
                                        round(boss.w) + 18, round(boss.h) + 18)
                pygame.draw.rect(screen, (255, 225, 133), boss_rect, width=4, border_radius=15)
                pygame.draw.rect(screen, (255, 249, 213), boss_rect.inflate(-8, -8), width=2, border_radius=12)

    def _draw_player(self, screen: pygame.Surface, game: Game) -> None:
        x, y = game.camera.world_to_screen(game.player.x, game.player.y)
        self._draw_profile_trail(screen, game, game.player, x, y)
        if not self.character_sprites.draw(
            screen,
            game.player,
            screen_x=x,
            screen_y=y,
            animation_time=game.elapsed_seconds,
            shooting=game.input.is_down("shoot"),
            palette=getattr(game, "profile_palette", "classic"),
        ):
            warning = self.small_font.render(
                f"{game.player.character_type.upper()} ORIGINAL SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(warning, (round(x), round(y - 18)))

    def _draw_partner(self, screen: pygame.Surface, game: Game) -> None:
        player = game.partner
        if player is None:
            return
        x, y = game.camera.world_to_screen(player.x, player.y)
        self._draw_profile_trail(screen, game, player, x, y)
        if not self.character_sprites.draw(
            screen, player, screen_x=x, screen_y=y,
            animation_time=game.elapsed_seconds,
            shooting=game.partner_input.is_down("shoot"),
            palette=getattr(game, "profile_palette", "classic"),
        ):
            pygame.draw.ellipse(screen, (255, 215, 120), (round(x), round(y), round(player.width), round(player.height)))
        label = self.small_font.render("P2", True, (255, 235, 155))
        screen.blit(label, (round(x + player.width / 2 - label.get_width() / 2), round(y - 17)))

    def _draw_profile_trail(self, screen: pygame.Surface, game: Game, player, x: float, y: float) -> None:
        """Draw a cosmetic wake behind the diver; it never affects physics."""
        if getattr(game, "accessibility", {}).get("reduced_motion", False):
            return
        style = getattr(game, "trail_style", "none")
        colours = {"bubbles": (130, 225, 245), "stardust": (220, 195, 255), "coral": (255, 170, 140)}
        colour = colours.get(style)
        if colour is None:
            return
        phase = game.elapsed_seconds * 4.0
        for index in range(3):
            offset = index * 13
            px = round(x + player.width / 2 - player.facing * (24 + offset))
            py = round(y + player.height / 2 + math.sin(phase - index) * 5)
            radius = 2 + index % 2
            if style == "bubbles":
                pygame.draw.circle(screen, colour, (px, py), radius, width=1)
            elif style == "stardust":
                pygame.draw.line(screen, colour, (px - radius, py), (px + radius, py), 1)
                pygame.draw.line(screen, colour, (px, py - radius), (px, py + radius), 1)
            else:
                pygame.draw.circle(screen, colour, (px, py), radius)

    def _draw_sonar_markers(self, screen: pygame.Surface, game: Game) -> None:
        """Pin revealed off-screen sonar targets to the nearest visible screen edge."""
        settings = getattr(game, "accessibility", {})
        if not settings.get("sound_radar_enabled", True):
            return
        from .sonar_radar import edge_indicator_position

        markers = sorted(
            getattr(game, "sonar_markers", ()),
            key=lambda item: float(item.get("distance", float("inf"))),
        )
        for marker in markers[:4]:
            sx, sy = game.camera.world_to_screen(float(marker["x"]), float(marker["y"]))
            position = edge_indicator_position(sx, sy, self.width, self.height)
            if position is None:
                continue
            x, y = position
            centre = (round(x), round(y))
            pygame.draw.circle(screen, (9, 38, 58), centre, 13)
            pygame.draw.circle(screen, (105, 238, 239), centre, 10, width=2)
            dx, dy = sx - x, sy - y
            length = max(1.0, math.hypot(dx, dy))
            ux, uy = dx / length, dy / length
            px, py = -uy * 5.5, ux * 5.5
            tip = (round(x + ux * 10), round(y + uy * 10))
            base = (x - ux * 4, y - uy * 4)
            pygame.draw.polygon(screen, (230, 255, 246), [tip, (round(base[0] + px), round(base[1] + py)), (round(base[0] - px), round(base[1] - py))])
            pygame.draw.circle(screen, (230, 255, 246), centre, 3)
            label = str(marker.get("label", "Echo"))[:22]
            distance = float(marker.get("distance", 0.0))
            text = self.small_font.render(f"{label} · {round(distance)}", True, (230, 255, 246))
            text_x = max(8, min(self.width - text.get_width() - 8, round(x - text.get_width() / 2)))
            text_y = max(112, min(self.height - text.get_height() - 42, round(y + 15)))
            background = pygame.Rect(text_x - 4, text_y - 2, text.get_width() + 8, text.get_height() + 4)
            pygame.draw.rect(screen, (7, 29, 48), background, border_radius=5)
            screen.blit(text, (text_x, text_y))

    @staticmethod
    def _draw_hud_icon(screen: pygame.Surface, kind: str, centre: tuple[int, int], size: int, colour: tuple[int, int, int]) -> None:
        """Draw crisp status pictograms with vector primitives, never font glyphs."""
        x, y = centre
        s = max(5, size // 2)
        w = max(2, size // 7)
        dark = (12, 49, 67)
        if kind == "heart":
            pygame.draw.polygon(screen, colour, [(x,y+s),(x-s,y),(x-s,y-s//2),(x-s//2,y-s),(x,y-s//3),(x+s//2,y-s),(x+s,y-s//2),(x+s,y)])
        elif kind in {"star", "badge"}:
            pts = [(round(x+math.cos(-math.pi/2+i*math.tau/10)*(s if i%2==0 else s*.48)), round(y+math.sin(-math.pi/2+i*math.tau/10)*(s if i%2==0 else s*.48))) for i in range(10)]
            pygame.draw.polygon(screen, colour, pts)
            if kind == "badge": pygame.draw.circle(screen, dark, centre, max(2,s//3), 1)
        elif kind in {"player", "easy"}:
            pygame.draw.circle(screen, colour, (x,y-s//2), max(2,s//3))
            pygame.draw.rect(screen, colour, pygame.Rect(x-s//2,y,s,s), border_radius=3)
        elif kind == "hard":
            pygame.draw.line(screen, colour, (x-s,y+s), (x+s,y-s), w)
            pygame.draw.line(screen, colour, (x-s//2,y-s), (x+s//2,y+s), w)
        elif kind == "skull":
            pygame.draw.circle(screen, colour, (x,y-1), s-2)
            pygame.draw.rect(screen, colour, pygame.Rect(x-s//2,y+s//3,s,s//2), border_radius=2)
            pygame.draw.circle(screen,dark,(x-s//3,y-1),2); pygame.draw.circle(screen,dark,(x+s//3,y-1),2)
        elif kind == "lightning":
            pygame.draw.polygon(screen,colour,[(x+1,y-s),(x-s//2,y),(x,y),(x-s//4,y+s),(x+s,y-s//3),(x+s//4,y-s//3)])
        elif kind in {"objective", "trial"}:
            pygame.draw.polygon(screen,colour,[(x,y-s),(x+s,y),(x,y+s),(x-s,y)]); pygame.draw.circle(screen,dark,centre,max(2,s//3))
        elif kind == "air":
            pygame.draw.circle(screen,colour,centre,s-2,w); pygame.draw.circle(screen,colour,(x-s//3,y-s//3),2)
        elif kind == "pressure":
            pygame.draw.arc(screen,colour,pygame.Rect(x-s,y-s,2*s,2*s),math.pi,math.tau,w); pygame.draw.line(screen,colour,centre,(x+s//2,y-s//2),w)
        elif kind == "shade":
            pygame.draw.circle(screen,colour,centre,s-1); pygame.draw.circle(screen,dark,(x+s//2,y-s//3),s-2)
        elif kind == "guardian":
            pygame.draw.polygon(screen,colour,[(x-s,y-s//2),(x-s//2,y),(x,y-s),(x+s//2,y),(x+s,y-s//2),(x+s//2,y+s//2),(x-s//2,y+s//2)]); pygame.draw.line(screen,colour,(x-s,y+s),(x+s,y+s),w)
        elif kind in {"snowflake", "rune"}:
            for a in (0,math.pi/3,2*math.pi/3):
                dx,dy=math.cos(a)*s,math.sin(a)*s; pygame.draw.line(screen,colour,(round(x-dx),round(y-dy)),(round(x+dx),round(y+dy)),w)
        elif kind in {"leaf", "coral"}:
            pygame.draw.ellipse(screen,colour,pygame.Rect(x-s,y-s//2,2*s,s),w); pygame.draw.line(screen,colour,(x-s//2,y+s//3),(x+s//2,y-s//3),w)
            if kind == "coral": pygame.draw.line(screen,colour,(x,y+s//3),(x,y+s),w); pygame.draw.line(screen,colour,(x,y+s//2),(x-s//2,y+s//4),w); pygame.draw.line(screen,colour,(x,y+s//2),(x+s//2,y+s//4),w)
        elif kind in {"shell", "wave"}:
            pygame.draw.arc(screen,colour,pygame.Rect(x-s,y-s,2*s,2*s),math.pi,math.tau,w); pygame.draw.lines(screen,colour,False,[(x-s,y+s//3),(x-s//3,y),(x+s//3,y+s//3),(x+s,y)],w)
        else:
            pygame.draw.circle(screen,colour,centre,s-2,w); pygame.draw.line(screen,colour,(x-s,y),(x+s,y),w); pygame.draw.line(screen,colour,(x,y-s),(x,y+s),w)

    def _draw_hud(self, screen: pygame.Surface, game: Game) -> None:
        """Draw the gameplay status as a compact, wrapping strip of icon chips."""
        settings = getattr(game, "accessibility", {})
        scale = 1.28 if settings.get("large_text") else 1.0
        high = settings.get("high_contrast", False)
        text_colour = (255, 255, 255) if high else (235, 250, 246)
        icon_colour = (255, 245, 90) if high else (143, 227, 238)
        border_colour = (255, 255, 255) if high else (50, 137, 154)
        chip_font = self._font(round(19 * scale))
        small = self._font(round(17 * scale))
        pad_x, gap, chip_height = round(7 * scale), round(5 * scale), round(29 * scale)
        x, y = round(10 * scale), round(8 * scale)
        right = self.width - round(10 * scale)

        for icon, value, label in build_hud_chips(game):
            icon_size = round(19 * scale)
            value_surface = chip_font.render(value, True, text_colour)
            chip_width = pad_x * 2 + icon_size + round(7 * scale) + value_surface.get_width()
            if x > round(10 * scale) and x + chip_width > right:
                x = round(10 * scale)
                y += chip_height + gap
            rect = pygame.Rect(x, y, min(chip_width, right - x), chip_height)
            pygame.draw.rect(screen, (3, 30, 53, 225), rect, border_radius=6)
            pygame.draw.rect(screen, border_colour, rect, width=1, border_radius=6)
            icon_x = x + pad_x + icon_size // 2
            icon_y = y + chip_height // 2
            value_y = y + (chip_height - value_surface.get_height()) // 2
            self._draw_hud_icon(screen, icon, (icon_x, icon_y), icon_size, icon_colour)
            screen.blit(value_surface, (x + pad_x + icon_size + round(7 * scale), value_y))
            if icon == "star":
                _remaining, fraction = score_life_meter(game.score)
                meter_width = max(0, rect.width - round(6 * scale))
                meter_y = rect.bottom - round(3 * scale)
                pygame.draw.rect(
                    screen, (22, 73, 91),
                    pygame.Rect(rect.left + round(3 * scale), meter_y, meter_width, round(2 * scale)),
                    border_radius=2,
                )
                filled_width = round(meter_width * fraction)
                if filled_width:
                    pygame.draw.rect(
                        screen, (242, 193, 78),
                        pygame.Rect(rect.left + round(3 * scale), meter_y, filled_width, round(2 * scale)),
                        border_radius=2,
                    )
            x += chip_width + gap

        # Keep the transient gameplay hint, but constrain it to a single line.
        message = str(getattr(game, "status_message", "") or "")
        if message:
            message_font = small
            available = self.width - round(24 * scale)
            rendered = message_font.render(message, True, text_colour)
            if rendered.get_width() > available:
                while message and message_font.size(message + "…")[0] > available:
                    message = message[:-1]
                rendered = message_font.render(message.rstrip() + "…", True, text_colour)
            message_y = y + chip_height + round(4 * scale)
            screen.blit(rendered, (round(12 * scale), message_y))

        # Compact key hints replace the former multi-clause control sentence.
        hints = "WASD move  ·  F fire  ·  E use  ·  Q sonar  ·  P pause"
        if game.shade is not None:
            hints += "  ·  R record  T replay"
        if game.partner is not None:
            hints += "  ·  P2 arrows / RCtrl / RShift / RAlt"
        controls = small.render(hints, True, (255, 255, 255) if high else (207, 236, 235))
        screen.blit(controls, (round(12 * scale), self.height - controls.get_height() - round(8 * scale)))

    def _draw_completion(self, screen: pygame.Surface, game: Game) -> None:
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((2, 20, 34, 185))
        screen.blit(overlay, (0, 0))
        title = self.font.render(
            (f"ECHO {game.bonus_stage} — {game.world.world_name.upper()} COMPLETE" if game.is_bonus else f"{game.world.world_name.upper()} — DIVE {(game.world.number - 1) % 3 + 1} COMPLETE"),
            True,
            (239, 255, 244),
        )
        sub = self.small_font.render(
            (f"{game.bonus_encounter.name} has fallen. Echo {game.bonus_stage} is restored." if game.is_bonus and game.bonus_encounter else f"{game.world.name if hasattr(game.world, 'name') else game.world.world_name} objective complete."),
            True,
            (191, 231, 221),
        )
        screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 22))
        screen.blit(sub, (self.width // 2 - sub.get_width() // 2, self.height // 2 + 12))
