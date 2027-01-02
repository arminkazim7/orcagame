"""Pygame application state and gameplay for the migrated campaign stages.

Requirements: OG-GAME-001, OG-GAME-002, OG-GAME-003, OG-GAME-004, OG-GAME-005, OG-GAME-006, OG-GAME-007, OG-GAME-008.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Any

from .camera import Camera
from .config import (
    CONTACT_CALL_RANGE, FALL_RECOVERY_MARGIN, INITIAL_INVULNERABILITY_SECONDS,
    MAX_FRAME_DELTA_SECONDS,
    JOURNAL_SCAN_RADIUS, MAX_LIVES, PEARL_SCORE_AWARD, PICKUP_COLLISION_SIZE,
    PLAYER_DAMAGE_INVULNERABILITY_SECONDS, PLAYER_FALL_INVULNERABILITY_SECONDS,
    PLAYER_SHOT_COOLDOWN_SECONDS, PROJECTILE_SPREAD_SPEED, PROJECTILE_SPEED,
    PROTECTION_INVULNERABILITY_SECONDS, RECOVERY_FREEZE_SECONDS,
    RECOVERY_INVULNERABILITY_SECONDS, RECOVERY_LIVES, SCORE_LIFE_THRESHOLD,
    SHOT_ENEMY_SCORE_AWARD, SIMULATION_STEP, STARTING_LIVES,
    PARTNER_INITIAL_INVULNERABILITY_SECONDS, GROUND_Y, WINDOW_HEIGHT, WINDOW_WIDTH,
)
from .controls import InputState, PLAYER_TWO_DEFAULT_ACTION_BINDINGS
from .enemies import DIFFICULTY, WalkerSystem
from .bosses import BossSystem
from .models import Platform, Player, Projectile
from .physics import SwimPhysics
from .puzzle import (
    LevelOnePuzzle, LevelTwoPuzzle, LevelThreePuzzle, LevelFourPuzzle,
    sync_level_one_geometry, create_level_one_platforms,
)
from .level_five import LevelFivePuzzle
from .level_six import LevelSixPuzzle
from .level_seven import LevelSevenPuzzle
from .level_eight import LevelEightPuzzle
from .level_nine import LevelNinePuzzle
from .level_ten import LevelTenPuzzle, LEVEL_TEN_FIELDS, sync_level_ten_geometry, create_level_ten_gate_platforms
from .level_eleven import LevelElevenPuzzle
from .level_twelve import LevelTwelvePuzzle
from .level_thirteen import LevelThirteenPuzzle
from .level_fourteen import LevelFourteenPuzzle, sync_level_fourteen_geometry, create_level_fourteen_floe_platforms
from .level_fifteen import LevelFifteenPuzzle
from .level_sixteen import LevelSixteenPuzzle
from .level_seventeen import LevelSeventeenPuzzle
from .level_eighteen import LevelEighteenPuzzle, PressureDepthSystem
from .level_nineteen import LevelNineteenPuzzle, NornsShadeSystem, sync_level_nineteen_geometry, create_level_nineteen_shade_gate
from .level_twenty import LevelTwentyPuzzle
from .level_twenty_one import LevelTwentyOnePuzzle
from .world import CampaignLevel, create_campaign_level
from .custom_puzzle import CustomLevelPuzzle
from .campaign_objectives import initial_campaign_objective, campaign_completion_message
from .movable_objects import MagneticFieldSpec, MovableObjectSet, ObjectSpec, nearest_stop
from .moving_platforms import MovingPlatformSet
from .ecosystem_fields import FieldSpec
from .sprite_manifest import SUPPORTED_CHARACTERS
from .bonus_runtime import EchoEncounter, EchoPuzzle, create_echo_world
from .environment import (
    BreathPocket, BreathSystem, BioluminescenceSystem, TrenchLightingSystem,
    DirectionalPressureField, PressureDome, PressureEmitter, PressureRelay, PressureNetwork,
    PressureDepthSystem as GenericPressureDepthSystem, apply_pressure_fields,
)
from .surface import SurfaceSystem
from .tide_trials import TideTrialPuzzle
from .journal import nearest_species
from .sonar_radar import sonar_caption


MAX_SCORE_INCREMENT = 1_000_000


@dataclass
class CustomPressureNetworkRuntime:
    """Runtime state for one authored pressure emitter network."""

    device_id: str | None
    device_value: Any
    network: PressureNetwork
    cooldown: float = 0.0
    active: bool = False
    warning: float = 0.0
    pending_burst: bool = False
    just_fired: bool = False


def _same_typed_state(actual, expected) -> bool:
    """Match authored puzzle states like JavaScript strict equality (===)."""
    return type(actual) is type(expected) and actual == expected



def _create_level_two_puzzle(world):
    return LevelTwoPuzzle(
        predator_prey=world.predator_prey,
        include_default_predator_prey=False,
    )


_CAMPAIGN_PUZZLE_FACTORIES = {
    1: lambda _world: LevelOnePuzzle(),
    2: _create_level_two_puzzle,
    3: lambda _world: LevelThreePuzzle(),
    4: lambda _world: LevelFourPuzzle(),
    5: lambda _world: LevelFivePuzzle(),
    6: lambda _world: LevelSixPuzzle(),
    7: lambda _world: LevelSevenPuzzle(),
    8: lambda _world: LevelEightPuzzle(),
    9: lambda _world: LevelNinePuzzle(),
    10: lambda _world: LevelTenPuzzle(),
    11: lambda _world: LevelElevenPuzzle(),
    12: lambda _world: LevelTwelvePuzzle(),
    13: lambda _world: LevelThirteenPuzzle(),
    14: lambda _world: LevelFourteenPuzzle(),
    15: lambda _world: LevelFifteenPuzzle(),
    16: lambda _world: LevelSixteenPuzzle(),
    17: lambda _world: LevelSeventeenPuzzle(),
    18: lambda _world: LevelEighteenPuzzle(),
    19: lambda _world: LevelNineteenPuzzle(),
    20: lambda _world: LevelTwentyPuzzle(),
    21: lambda _world: LevelTwentyOnePuzzle(),
}


def _create_campaign_puzzle(world):
    factory = _CAMPAIGN_PUZZLE_FACTORIES.get(world.number)
    if factory is None:
        raise NotImplementedError(
            f"Campaign level {world.number} has no puzzle runtime."
        )
    return factory(world)


def _active_players(game):
    return (game.player, game.partner) if game.partner is not None else (game.player,)


def _update_default_puzzle(game, delta_time):
    game.puzzle.update(delta_time)


def _update_pair_puzzle(game, delta_time):
    game.puzzle.update(delta_time, game.player, game.partner)


def _update_players_puzzle(game, delta_time):
    game.puzzle.update(delta_time, _active_players(game))


def _update_bonus_puzzle(game, delta_time):
    game.puzzle.update(delta_time, _active_players(game), game.active_platforms)


def _update_level_two_puzzle(game, delta_time):
    previous_hint = game.puzzle.last_hint
    solid_rects = tuple(
        (platform.x, platform.y, platform.width, platform.height)
        for platform in game.world.platforms
    )
    game.puzzle.update(
        delta_time, game.player, game.partner, collision_rects=solid_rects,
    )
    if game.puzzle.last_hint and game.puzzle.last_hint != previous_hint:
        game._set_message(game.puzzle.last_hint)


def _update_level_five_puzzle(game, delta_time):
    game.puzzle.update(delta_time, game.player, game.partner)
    if game.puzzle.completed and not getattr(game, "_archive_announced", False):
        game._archive_announced = True
        game._set_message("The archive lift is powered. Swim to the exit.")


def _update_level_seventeen_puzzle(game, delta_time):
    game.puzzle.update(delta_time, _active_players(game))
    if getattr(game.puzzle, "thermal_warning", ""):
        game._set_message(game.puzzle.thermal_warning, 2.4)


def _update_level_twenty_one_puzzle(game, delta_time):
    previous_hint = game.puzzle.last_hint
    game.puzzle.update(delta_time, game.player, game.partner)
    if game.puzzle.last_hint and game.puzzle.last_hint != previous_hint:
        game._set_message(game.puzzle.last_hint)


MAX_AUDIO_EVENTS = 256
MAX_JOURNAL_EVENTS = 128


def _append_bounded_event(events: list, event: object, limit: int) -> None:
    """Append a transient event while retaining only the newest entries."""
    events.append(event)
    if len(events) > limit:
        del events[:-limit]


_PUZZLE_UPDATE_ADAPTERS = {
    LevelOnePuzzle: _update_players_puzzle,
    LevelTwoPuzzle: _update_level_two_puzzle,
    LevelThreePuzzle: _update_players_puzzle,
    LevelFourPuzzle: _update_pair_puzzle,
    LevelFivePuzzle: _update_level_five_puzzle,
    LevelSixPuzzle: _update_players_puzzle,
    LevelNinePuzzle: _update_players_puzzle,
    LevelSixteenPuzzle: _update_pair_puzzle,
    LevelSeventeenPuzzle: _update_level_seventeen_puzzle,
    LevelEighteenPuzzle: _update_pair_puzzle,
    LevelTwentyOnePuzzle: _update_level_twenty_one_puzzle,
    EchoPuzzle: _update_bonus_puzzle,
    TideTrialPuzzle: _update_pair_puzzle,
}

# These runtimes intentionally own their update loop and accept only dt.
# Keeping the list explicit prevents a newly added puzzle from silently using
# the wrong call signature.
_PUZZLE_DEFAULT_UPDATE_TYPES = frozenset({
    LevelSevenPuzzle,
    LevelEightPuzzle,
    LevelTenPuzzle,
    LevelElevenPuzzle,
    LevelTwelvePuzzle,
    LevelThirteenPuzzle,
    LevelFourteenPuzzle,
    LevelFifteenPuzzle,
    LevelNineteenPuzzle,
    LevelTwentyPuzzle,
    CustomLevelPuzzle,
})


def _puzzle_update_adapter(puzzle):
    puzzle_type = type(puzzle)
    adapter = _PUZZLE_UPDATE_ADAPTERS.get(puzzle_type)
    if adapter is not None:
        return adapter
    if puzzle_type in _PUZZLE_DEFAULT_UPDATE_TYPES:
        return _update_default_puzzle
    raise TypeError(
        f"Puzzle runtime {puzzle_type.__name__} has no registered update adapter."
    )


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def _segment_intersects_rect(
    x1: float, y1: float, x2: float, y2: float,
    left: float, top: float, width: float, height: float,
) -> bool:
    """Return whether a line segment intersects an axis-aligned rectangle."""
    dx = x2 - x1
    dy = y2 - y1
    lower = 0.0
    upper = 1.0
    for direction, distance in (
        (-dx, x1 - left),
        (dx, left + width - x1),
        (-dy, y1 - top),
        (dy, top + height - y1),
    ):
        if direction == 0:
            if distance < 0:
                return False
            continue
        ratio = distance / direction
        if direction < 0:
            lower = max(lower, ratio)
        else:
            upper = min(upper, ratio)
        if lower > upper:
            return False
    return True



def _sync_level_one_geometry(game):
    sync_level_one_geometry(
        game.puzzle, game.active_platforms, game._closed_gate, game._seedshot_shelf,
    )


def _sync_level_ten_geometry(game):
    sync_level_ten_geometry(game.puzzle, game.active_platforms, game._kelp_gate_platforms)


def _sync_level_fourteen_geometry(game):
    sync_level_fourteen_geometry(
        game.puzzle, game.active_platforms, game._ice_floe_platforms,
    )


def _sync_level_nineteen_geometry(game):
    sync_level_nineteen_geometry(game.puzzle, game.active_platforms, game._norns_gate)


_PUZZLE_GEOMETRY_SYNC = {
    LevelOnePuzzle: _sync_level_one_geometry,
    LevelTenPuzzle: _sync_level_ten_geometry,
    LevelFourteenPuzzle: _sync_level_fourteen_geometry,
    LevelNineteenPuzzle: _sync_level_nineteen_geometry,
}


class Game:
    """Owns the active migrated stage, gameplay state, simulation and camera."""

    def __init__(
        self, level_number: int = 1, difficulty: str = "easy", *,
        bonus_stage: int | None = None, boss_id: str | None = None, boss_sprite_id: str | None = None, coop: bool = False,
        tide_trial: dict | None = None, custom_level: CampaignLevel | None = None,
        custom_objective: dict | None = None, custom_puzzle_devices: tuple[dict, ...] = (),
    ) -> None:
        if difficulty not in DIFFICULTY:
            allowed = ", ".join(sorted(DIFFICULTY))
            raise ValueError(f"Unknown difficulty {difficulty!r}; expected one of: {allowed}.")
        if isinstance(level_number, bool) or not isinstance(level_number, int):
            raise ValueError("level_number must be an integer from 1 to 21.")
        if bonus_stage is not None and (
            isinstance(bonus_stage, bool) or not isinstance(bonus_stage, int)
            or bonus_stage not in range(1, 9)
        ):
            raise ValueError("bonus_stage must be an integer from 1 to 8.")

        self.is_tide_trial = tide_trial is not None
        self.tide_trial = dict(tide_trial) if tide_trial is not None else None
        self.is_custom = custom_level is not None
        self.custom_objective = dict(custom_objective or {"type": "reach_exit"})
        if tide_trial is not None:
            level_number = int(tide_trial["realm"]["level"])
        if self.is_custom:
            level_number = 0
        self.is_bonus = bonus_stage is not None
        self.is_boss_mode = boss_id is not None or (
            bonus_stage == 8 and boss_sprite_id == "primordial-convergence"
        )
        self.boss_mode_id = boss_sprite_id or boss_id
        self.is_convergence = bonus_stage == 8
        self.bonus_stage = bonus_stage
        self._initialize_world(level_number, custom_level)
        self.difficulty = difficulty
        self._initialize_players_and_controls(coop)
        self.input = InputState()
        self.physics = SwimPhysics()
        self._initialize_level_runtime(custom_puzzle_devices)
        if self.is_tide_trial:
            self.puzzle = TideTrialPuzzle(tide_trial, self.world.width, world_scale_y=GROUND_Y / 480.0)
            self.status_message = f"TIDE TRIAL · {tide_trial['title']} · {tide_trial['tier'].upper()}"
        self._initialize_pressure_systems()

        surface_profile = self.world.surface_profile
        self.surface_system = SurfaceSystem(surface_profile) if surface_profile is not None and not self.is_tide_trial else None
        self._initialize_breath_system()

        self._initialize_visual_and_shade_systems()

        self._initialize_boss_systems(difficulty)
        self._initialize_camera_and_game_state()


        self._initialize_platform_runtime()
        self._sync_puzzle_geometry()
        if self.is_boss_mode:
            assert self.boss_arena is not None
            arena_x, arena_y, _arena_width, _arena_height = self.boss_arena
            self.player.x = arena_x + 120
            self.player.y = arena_y - self.player.height
            self.player.vx = self.player.vy = 0.0
            if self.partner is not None:
                self.partner.x = arena_x + 190
                self.partner.y = arena_y - self.partner.height
                self.partner.vx = self.partner.vy = 0.0
            self.walkers.enemies.clear()
            if self.is_convergence and boss_sprite_id == "primordial-convergence":
                # Launch the final Echo encounter directly, bypassing its realm puzzle.
                self.bonus_encounter = EchoEncounter(8, self.boss_arena, self.difficulty)
                boss_name = self.bonus_encounter.name
            else:
                if self.world.boss_id != boss_id:
                    raise ValueError(f"Boss {boss_id!r} does not match the selected campaign arena.")
                self.bosses.spawn(boss_id, self.difficulty, self.boss_arena)
                if boss_sprite_id is not None:
                    # Keep the authored campaign mechanics/arena while rendering the
                    # selected ascendant/echo/void sprite variant.
                    self.bosses.boss.id = boss_sprite_id
                boss_name = self.bosses.boss.name
            self.boss_started = True
            self._set_message(f"{boss_name} awaits. Defeat the guardian!", 5.0)

    def _initialize_camera_and_game_state(self) -> None:
        """Initialize the camera and transient gameplay/presentation state."""
        self.camera = Camera(
            viewport_width=WINDOW_WIDTH,
            viewport_height=WINDOW_HEIGHT,
            world_width=self.world.width,
            world_height=self.world.height,
        )
        self.camera.follow(
            self.player, self.partner,
            look_ahead_y=self.surface_system.camera_lookahead() if self.surface_system else 0.0,
            allow_above_world=self.surface_system is not None,
        )

        self.elapsed_seconds = 0.0
        # Presentation-only audio events are transient and intentionally not saved.
        self.audio_events: list[tuple[str, dict[str, object]]] = []
        self.sonar_markers: list[dict[str, object]] = []
        self.accessibility = {"sound_radar_enabled": True, "sonar_captions_enabled": True}
        self.running = True
        self.level_complete = False

        self.lives = STARTING_LIVES
        self.score = 0
        self.deaths = 0
        self.badges: set[int] = set()
        self.collected_ids: set[str] = set()
        self.checkpoint: tuple[float, float] | None = None

        self.status_message = (
            f"TIDE TRIAL · {self.tide_trial['title']} · {self.tide_trial['tier'].upper()}"
            if self.is_tide_trial
            else f"{self.puzzle.definition.get('title', 'Restore the Echo devices.')}. Use Q to reveal hidden devices and E to interact."
            if self.is_bonus
            else f"{self.custom_objective.get('title', 'Complete the custom level objective.')}. Explore the level and interact with its devices to make progress."
            if self.is_custom
            else initial_campaign_objective(self.puzzle)
        )
        self.status_remaining = 0.0
        self.interact_was_held = False
        self.sonar_was_held = False
        self.journal_events: list[dict[str, str]] = []
        self.journal_discovered: set[str] = set()
        self.shoot_cooldown = 0.0
        self.projectiles: list[Projectile] = []
        self.freeze_seconds = 0.0
        self.fall_recovery_seconds = 0.0
        self.partner_fall_recovery_seconds = 0.0

    def _initialize_world(
        self, level_number: int, custom_level: CampaignLevel | None,
    ) -> None:
        """Select and prepare the authored world for the requested game mode."""
        if self.is_bonus:
            if self.bonus_stage not in (1, 2, 3, 4, 5, 6, 7, 8):
                raise ValueError("bonus_stage must be an integer from 1 to 8.")
            self.world = create_echo_world(self.bonus_stage)
            level_number = self.world.number
        elif self.is_custom:
            self.world = custom_level
        else:
            if level_number not in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21):
                raise ValueError("level_number must be an integer from 1 to 21.")
            self.world = create_campaign_level(level_number)
        if self.is_tide_trial:
            self.world = replace(
                self.world,
                width=1_800,
                height=840,
                start=(135.0, 420.0),
                exit_bounds=(1_687.5, 412.0, 63.75, 52.0),
                platforms=(Platform(0, GROUND_Y, 1_800, 360, False, "tide-trial-floor"),),
                hazards=(),
                decorations=(),
                enemy_spawn_points=(),
                collectibles=(),
                boss_id=None,
            )

    def _initialize_players_and_controls(self, coop: bool) -> None:
        """Create player actors and initialize their input state."""
        self.player = Player(x=self.world.start[0], y=self.world.start[1])
        self.player.invulnerability_seconds = INITIAL_INVULNERABILITY_SECONDS
        self.coop_enabled = bool(coop)
        self.partner: Player | None = None
        self.partner_input = InputState(bindings=dict(PLAYER_TWO_DEFAULT_ACTION_BINDINGS))
        self.partner_shoot_cooldown = 0.0
        self.partner_interact_was_held = False
        self.partner_sonar_was_held = False
        self.call_whistle_was_held = False
        self.call_pulse_was_held = False
        self.call_contact_was_held = False
        self.partner_call_whistle_was_held = False
        self.partner_call_pulse_was_held = False
        self.partner_call_contact_was_held = False
        if self.coop_enabled:
            self.partner = Player(x=min(self.world.width - 80, self.player.x + 82), y=self.player.y, character_type="raccoon")
            self.partner.invulnerability_seconds = PARTNER_INITIAL_INVULNERABILITY_SECONDS

    def _initialize_level_runtime(
        self, custom_puzzle_devices: tuple[dict, ...],
    ) -> None:
        """Create custom environment data and the mode-specific puzzle runtime."""
        self.movable_objects = self._create_custom_movable_objects()
        self.ecosystem_fields = tuple(FieldSpec.from_mapping(item) for item in self.world.ecosystem_fields)
        self.current_zones = tuple(dict(item) for item in self.world.current_zones)
        self.gravity_fields = tuple(dict(item) for item in self.world.gravity_fields)
        self.kelp_fields = tuple(dict(item) for item in self.world.kelp_fields)
        self.custom_moving_platforms = (
            MovingPlatformSet(self.world.moving_platforms)
            if self.is_custom and self.world.moving_platforms else None
        )
        self.movable_object_stops: dict[str, int] = {}
        if self.is_custom:
            self.puzzle = CustomLevelPuzzle(
                self.custom_objective, self.world.collectibles,
                enemy_count=len(self.world.enemy_spawn_points),
                devices=custom_puzzle_devices or self.world.puzzle_devices,
                movable_object_ids=tuple(item["id"] for item in self.world.movable_objects),
                echo_surfaces=self.world.echo_surfaces,
                sonar_range=self.world.sonar_range,
                light_network=self.world.light_network,
                ecosystem_fields=self.ecosystem_fields,
                current_zones=self.current_zones,
                kelp_fields=self.kelp_fields,
                predator_prey=self.world.predator_prey,
            )
        elif self.is_bonus:
            self.puzzle = EchoPuzzle(self.bonus_stage)
        else:
            self.puzzle = _create_campaign_puzzle(self.world)

    def _initialize_visual_and_shade_systems(self) -> None:
        """Create authored lighting and shade-trace systems for this world."""
        self.bioluminescence = BioluminescenceSystem.from_decorations(self.world.decorations)
        trench_lighting_profile = (
            self.world.trench_lights
            if not (self.is_bonus or self.is_custom or self.is_tide_trial)
            else ()
        )
        self.trench_lighting = TrenchLightingSystem(trench_lighting_profile)
        custom_shade = self.custom_objective.get("shade") if self.is_custom else None
        if isinstance(self.puzzle, LevelNineteenPuzzle):
            self.shades = [NornsShadeSystem(), NornsShadeSystem()]
        elif isinstance(custom_shade, dict) and (custom_shade.get("interactions") or custom_shade.get("plates")):
            allowed_shade_devices = tuple(
                str(item) for item in custom_shade.get("interactions", ())
                if isinstance(item, str)
            )
            self.shades = [
                NornsShadeSystem(allowed_shade_devices)
                for _ in range(2 if self.partner is not None else 1)
            ]
        else:
            self.shades = []
        # Keep the original P1 attribute for callers that only need the first trace.
        self.shade = self.shades[0] if self.shades else None


    def _initialize_boss_systems(self, difficulty: str) -> None:
        """Create enemy and boss runtime systems and derive the boss arena."""
        walker_world = replace(self.world, number=min(self.bonus_stage, 7) * 3) if self.is_bonus else self.world
        self.walkers = WalkerSystem(walker_world, difficulty=difficulty)
        self.bosses = BossSystem()
        self.bonus_encounter: EchoEncounter | None = None
        self.boss_started = False
        self.boss_arena: tuple[float, float, float, float] | None = None
        if self.world.boss_id or self.is_bonus:
            boss_floor = next(
                (
                    platform for platform in reversed(self.world.platforms)
                    if not platform.one_way
                ),
                None,
            )
            if boss_floor is None:
                raise ValueError(
                    f"Level {self.world.number} requires a solid platform "
                    "to define its boss arena."
                )
            self.boss_arena = (boss_floor.x, boss_floor.y, boss_floor.width, 210.0)


    def _initialize_platform_runtime(self) -> None:
        """Create dynamic campaign and custom platform collections."""
        self._closed_gate, self._seedshot_shelf = (
            create_level_one_platforms()
            if isinstance(self.puzzle, LevelOnePuzzle) else (None, None)
        )
        self._norns_gate = (
            create_level_nineteen_shade_gate()
            if isinstance(self.puzzle, LevelNineteenPuzzle) else None
        )
        self.active_platforms = list(self.world.platforms)
        self._custom_kelp_gate_platforms = {
            str(field["id"]): Platform(
                float(field["gate"][0]), float(field["gate"][1]),
                float(field["gate"][2]), float(field["gate"][3]),
                False, f"custom-kelp-gate-{field['id']}",
            )
            for field in self.kelp_fields if field.get("gate") is not None
        } if self.is_custom else {}
        self._custom_moving_platform_platforms: dict[str, Platform] = {}
        if self.custom_moving_platforms is not None:
            definitions = self.custom_moving_platforms.definitions
            for definition, platform in zip(definitions, self.custom_moving_platforms.platforms()):
                object_id = str(definition["id"])
                self.active_platforms.append(platform)
                self._custom_moving_platform_platforms[object_id] = platform
        if self.is_bonus or isinstance(self.puzzle, LevelNineteenPuzzle):
            self.puzzle.light_obstacles = self.active_platforms
        self._kelp_gate_platforms = (
            create_level_ten_gate_platforms()
            if isinstance(self.puzzle, LevelTenPuzzle) and not self.is_tide_trial else {}
        )
        self._ice_floe_platforms = (
            create_level_fourteen_floe_platforms()
            if isinstance(self.puzzle, LevelFourteenPuzzle) and not self.is_tide_trial else {}
        )
        self._sync_puzzle_geometry()

    def _initialize_pressure_systems(self) -> None:
        pressure_profile = self.world.pressure_profile if self.is_custom else None
        self.custom_pressure_networks: list[CustomPressureNetworkRuntime] = []
        self.custom_water_volumes: list[dict[str, Any]] = []
        if pressure_profile is not None:
            self.custom_water_volumes = [
                {**dict(item), "surface_y": float(item.get("surface_y", item.get("y", 0.0)))}
                for item in pressure_profile.get("water_volumes", ())
            ]
        self.custom_pressure_network_active: dict[str, bool] = {}
        self.custom_pressure_network_warnings: dict[str, float] = {}
        if pressure_profile is not None:
            if "zone" in pressure_profile:
                pressure_domes = tuple(PressureDome(
                    id=str(item["id"]), x=float(item["x"]), y=float(item["y"]),
                    width=float(item["w"]), height=float(item["h"]),
                    device_id=(str(item["device_id"]) if item.get("device_id") is not None else None),
                    device_value=item.get("device_value", True),
                ) for item in pressure_profile.get("domes", ()))
                pressure_kwargs = {
                    "max_exposure": float(pressure_profile.get("max_exposure", 100.0)),
                    "exposure_per_second": float(pressure_profile.get("exposure_per_second", 16.0)),
                    "recovery_per_second": float(pressure_profile.get("recovery_per_second", 32.0)),
                    "warning_at": float(pressure_profile.get("warning_at", 60.0)),
                    "grace_seconds": float(pressure_profile.get("grace_seconds", 5.0)),
                    "damage_interval_seconds": float(pressure_profile.get("damage_interval_seconds", 2.5)),
                }
                self.pressure_depth = GenericPressureDepthSystem(
                    zone=tuple(float(value) for value in pressure_profile["zone"]),
                    domes=pressure_domes, **pressure_kwargs,
                )
                self.pressure_depth_partner = (
                    GenericPressureDepthSystem(
                        zone=tuple(float(value) for value in pressure_profile["zone"]),
                        domes=pressure_domes, **pressure_kwargs,
                    ) if self.partner is not None else None
                )
            else:
                self.pressure_depth = None
                self.pressure_depth_partner = None
            self.custom_pressure_fields = tuple(DirectionalPressureField(
                id=str(item["id"]), x=float(item["x"]), y=float(item["y"]),
                width=float(item["w"]), height=float(item["h"]),
                vx=float(item["vx"]), vy=float(item["vy"]),
                strength=float(item.get("strength", 1.0)),
                device_id=(str(item["device_id"]) if item.get("device_id") is not None else None),
                device_value=(item.get("device_value", True) if item.get("device_id") is not None else None),
            ) for item in pressure_profile.get("fields", ()))
            emitters = pressure_profile.get("emitters", ())
            relays = pressure_profile.get("relays", ())
            for emitter_data in emitters:
                emitter_id = str(emitter_data["id"])
                emitter = PressureEmitter(
                    id=emitter_id, x=float(emitter_data["x"]), y=float(emitter_data["y"]),
                    direction=tuple(float(value) for value in emitter_data["direction"]),
                    range=float(emitter_data["range"]), half_angle=float(emitter_data["half_angle"]),
                    strength=float(emitter_data["strength"]),
                    cooldown=float(emitter_data.get("cooldown", 0.0)),
                )
                linked_relays = tuple(PressureRelay(
                    id=str(item["id"]), x=float(item["x"]), y=float(item["y"]),
                    direction=tuple(float(value) for value in item["direction"]),
                    range=float(item["range"]), half_angle=float(item["half_angle"]),
                    strength_multiplier=float(item.get("strength_multiplier", 1.0)),
                ) for item in relays if item.get("emitter_id") == emitter_id)
                self.custom_pressure_networks.append(CustomPressureNetworkRuntime(
                    device_id=(
                        str(emitter_data["device_id"])
                        if emitter_data.get("device_id") is not None else None
                    ),
                    device_value=emitter_data.get("device_value", True),
                    network=PressureNetwork(emitter, linked_relays),
                ))
        else:
            is_level_eighteen = isinstance(self.puzzle, LevelEighteenPuzzle) and not self.is_tide_trial
            self.pressure_depth = PressureDepthSystem() if is_level_eighteen else None
            self.pressure_depth_partner = (
                PressureDepthSystem() if is_level_eighteen and self.partner is not None else None
            )
            self.custom_pressure_fields = ()

    def _initialize_breath_system(self) -> None:
        surface_profile = None if self.is_tide_trial else self.world.surface_profile
        breath_profile = self.world.breath_profile if self.is_custom else None
        if breath_profile is not None:
            pocket_records = tuple(breath_profile.get("pockets", ()))
            # When a breath pocket is also an authored surface opening, use
            # the opening's stable ID in the runtime. Keep the editable
            # breath-profile records untouched for source snapshot parity.
            surface_hole_ids = {}
            if surface_profile is not None:
                surface_hole_ids = {
                    (float(x), float(y), float(width), float(height)): str(hole_id)
                    for hole_id, x, y, width, height in surface_profile.holes
                }
            # Campaign levels that also author an ice/water surface use
            # that surface's waterline as the runtime breath-zone boundary.
            # Keep the exported breath_profile zone intact as source snapshot
            # data; this adapts only the running campaign-equivalent system.
            breath_zone = tuple(float(value) for value in breath_profile["zone"])
            if surface_profile is not None:
                waterline = float(surface_profile.waterline_y)
                breath_zone = (
                    0.0, waterline, float(self.world.width),
                    max(0.0, float(self.world.height) - waterline),
                )
            # Authored openings may straddle the waterline. Expand the zone
            # upward to include their full rectangles before validating them.
            if pocket_records:
                # Include complete authored pockets without widening a custom
                # hazard zone to the entire world. Preserve its horizontal
                # bounds and lower edge while extending only its top edge.
                zone_left, zone_y, zone_width, zone_height = breath_zone
                zone_top = min(zone_y, *(float(item["y"]) for item in pocket_records))
                zone_bottom = zone_y + zone_height
                breath_zone = (
                    zone_left, zone_top, zone_width,
                    max(0.0, zone_bottom - zone_top),
                )
            self.breath_system = BreathSystem(
                zone=breath_zone,
                pockets=tuple(BreathPocket(
                    surface_hole_ids.get(
                        (float(item["x"]), float(item["y"]), float(item["w"]), float(item["h"])),
                        str(item["id"]),
                    ),
                    float(item["x"]), float(item["y"]),
                    float(item["w"]), float(item["h"]),
                ) for item in pocket_records),
                max_air=float(breath_profile.get("max_air", 100.0)),
                drain_per_second=float(breath_profile.get("drain_per_second", 4.0)),
                refill_per_second=float(breath_profile.get("refill_per_second", 40.0)),
                warning_at=float(breath_profile.get("warning_at", 30.0)),
                grace_seconds=float(breath_profile.get("grace_seconds", 5.0)),
                damage_interval_seconds=float(breath_profile.get("damage_interval_seconds", 2.5)),
            )
        else:
            surface_holes = surface_profile.holes if surface_profile is not None else ()
            if surface_holes:
                # A custom opening can overlap the waterline; include the
                # complete opening in the validated survival-zone bounds.
                surface_zone_top = min(
                    float(surface_profile.waterline_y),
                    *(float(hole[2]) for hole in surface_holes),
                )
                self.breath_system = BreathSystem(
                    zone=(
                        0.0, surface_zone_top, float(self.world.width),
                        max(0.0, float(self.world.height) - surface_zone_top),
                    ),
                    pockets=tuple(
                        BreathPocket(hole_id, x, y, width, height)
                        for hole_id, x, y, width, height in surface_holes
                    ),
                )
            else:
                self.breath_system = None
        if self.is_tide_trial:
            self.breath_system = None

    def _validate_transition_breath_geometry(self, next_zone, next_pockets) -> None:
        """Validate the complete candidate breath profile before committing it."""
        if self.breath_system is None or (
            next_zone is None and next_pockets is None
        ):
            return
        candidate_zone = (
            next_zone if next_zone is not None else self.breath_system.zone
        )
        candidate_pockets = (
            next_pockets if next_pockets is not None else self.breath_system.pockets
        )
        if not 1 <= len(candidate_pockets) <= 32:
            raise ValueError("Breath system requires between 1 and 32 pockets")
        zx, zy, zw, zh = candidate_zone
        for item in candidate_pockets:
            if (
                not isinstance(item, BreathPocket)
                or not isinstance(item.id, str) or not item.id
                or not all(type(value) in (int, float) and math.isfinite(value)
                           for value in (item.x, item.y, item.width, item.height))
                or item.width <= 0 or item.height <= 0
                or item.x < zx or item.y < zy
                or item.x + item.width > zx + zw
                or item.y + item.height > zy + zh
            ):
                raise ValueError("Invalid breathing-pocket definition")

    def _validate_transition_pressure_geometry(
        self, pressure_systems, next_zone, next_domes,
    ) -> None:
        """Validate every candidate pressure profile before committing changes."""
        if not pressure_systems or (next_zone is None and next_domes is None):
            return
        for system in pressure_systems:
            candidate_zone = (
                next_zone if next_zone is not None else system.zone
            )
            candidate_domes = (
                next_domes if next_domes is not None else system.domes
            )
            if not 1 <= len(candidate_domes) <= 12:
                raise ValueError("Pressure system requires between 1 and 12 domes")
            zx, zy, zw, zh = candidate_zone
            for item in candidate_domes:
                if (
                    not isinstance(item, PressureDome)
                    or not isinstance(item.id, str) or not item.id
                    or not all(type(value) in (int, float) and math.isfinite(value)
                               for value in (item.x, item.y, item.width, item.height))
                    or item.width <= 0 or item.height <= 0
                    or item.x < zx or item.y < zy
                    or item.x + item.width > zx + zw
                    or item.y + item.height > zy + zh
                    or (item.device_id is not None and (
                        not isinstance(item.device_id, str) or not item.device_id
                        or type(item.device_value) not in (bool, int, str)
                    ))
                ):
                    raise ValueError("Invalid pressure dome definition")

    def transition_environment(
        self,
        *,
        waterline_y: float | None = None,
        breath_zone: tuple[float, float, float, float] | None = None,
        breath_pockets: tuple[BreathPocket, ...] | None = None,
        pressure_zone: tuple[float, float, float, float] | None = None,
        pressure_domes: tuple[PressureDome, ...] | None = None,
    ) -> None:
        """Atomically move authored environmental boundaries without resetting divers.

        Campaign triggers can use this when a sluice, floodgate or water-level
        objective changes the playable environment. Geometry is validated before
        any system is mutated. Existing per-diver air, exposure, grace and damage
        timers are deliberately retained.
        """
        def valid_rect(rect: object, label: str) -> tuple[float, float, float, float]:
            if not isinstance(rect, (tuple, list)) or len(rect) != 4 or any(
                type(value) not in (int, float) or not math.isfinite(value) for value in rect
            ):
                raise ValueError(f"{label} must contain four finite numbers")
            normalized = tuple(float(value) for value in rect)
            if normalized[2] <= 0 or normalized[3] <= 0:
                raise ValueError(f"{label} must have positive dimensions")
            return normalized

        next_surface_profile = None
        next_breath_zone = None
        next_breath_pockets = None
        next_pressure_zone = None
        next_pressure_domes = None

        (
            next_surface_profile, linked_breath_zone, linked_breath_pockets,
        ) = self._prepare_transition_waterline(
            waterline_y, breath_zone, breath_pockets,
        )
        if linked_breath_zone is not None:
            next_breath_zone = linked_breath_zone
            next_breath_pockets = linked_breath_pockets

        if breath_zone is not None:
            if self.breath_system is None:
                raise ValueError("This level has no breath system")
            next_breath_zone = valid_rect(breath_zone, "Breath zone")
        if breath_pockets is not None:
            if self.breath_system is None:
                raise ValueError("This level has no breath system")
            next_breath_pockets = self._normalize_transition_breath_pockets(
                breath_pockets, valid_rect,
            )

        pressure_systems = tuple(
            system for system in (self.pressure_depth, self.pressure_depth_partner)
            if system is not None
        )
        if pressure_zone is not None:
            # Validate caller geometry before checking whether this level has a
            # pressure system, preserving the transition's atomic error contract.
            next_pressure_zone = valid_rect(pressure_zone, "Pressure zone")
            if not pressure_systems:
                raise ValueError("This level has no pressure-depth system")
        if pressure_domes is not None:
            if not pressure_systems:
                raise ValueError("This level has no pressure-depth system")
            next_pressure_domes = self._normalize_transition_pressure_domes(
                pressure_domes, valid_rect,
            )

        self._validate_transition_breath_geometry(next_breath_zone, next_breath_pockets)
        self._validate_transition_pressure_geometry(
            pressure_systems, next_pressure_zone, next_pressure_domes,
        )

        self._commit_environment_transition(
            pressure_systems, next_surface_profile, next_breath_zone,
            next_breath_pockets, next_pressure_zone, next_pressure_domes,
        )



    def _prepare_transition_waterline(
        self,
        waterline_y: float | None,
        breath_zone: tuple[float, float, float, float] | None,
        breath_pockets: tuple[BreathPocket, ...] | None,
    ):
        """Validate a waterline change and derive linked surface/breath geometry."""
        if waterline_y is None:
            return None, None, None
        if type(waterline_y) not in (int, float) or not math.isfinite(waterline_y):
            raise ValueError("Waterline must be a finite number")
        if self.surface_system is None:
            raise ValueError("This level has no authored water surface")
        if not 0 < waterline_y < self.world.height:
            raise ValueError("Waterline must be inside the world bounds")
        old_y = self.surface_system.surface_y
        delta_y = float(waterline_y) - old_y
        profile = replace(
            self.surface_system.profile,
            waterline_y=float(waterline_y),
            holes=tuple(
                (hole_id, x, y + delta_y, width, height)
                for hole_id, x, y, width, height in self.surface_system.profile.holes
            ),
        )
        linked_zone = None
        linked_pockets = None
        # The campaign Arctic breath zone and shafts follow the surface unless
        # the caller supplies explicit breath geometry.
        if self.breath_system is not None and breath_zone is None and breath_pockets is None:
            expected_zone = (
                0.0, old_y, float(self.world.width), float(self.world.height - old_y),
            )
            if all(abs(a - b) <= 1e-6 for a, b in zip(self.breath_system.zone, expected_zone)):
                linked_zone = (
                    0.0, float(waterline_y), float(self.world.width),
                    float(self.world.height - float(waterline_y)),
                )
                linked_pockets = tuple(
                    BreathPocket(item.id, item.x, item.y + delta_y, item.width, item.height)
                    for item in self.breath_system.pockets
                )
        return profile, linked_zone, linked_pockets

    @staticmethod
    def _normalize_transition_breath_pockets(
        breath_pockets: tuple[BreathPocket, ...] | list[BreathPocket],
        valid_rect,
    ) -> tuple[BreathPocket, ...]:
        """Validate and normalize authored breathing-pocket definitions."""
        if not isinstance(breath_pockets, (tuple, list)) or not 1 <= len(breath_pockets) <= 32:
            raise ValueError("Breath system requires between 1 and 32 pockets")
        pocket_ids: set[str] = set()
        for item in breath_pockets:
            if not isinstance(item, BreathPocket) or not isinstance(item.id, str) or not item.id or item.id in pocket_ids:
                raise ValueError("Invalid breathing-pocket definition")
            valid_rect((item.x, item.y, item.width, item.height), "Breath pocket")
            pocket_ids.add(item.id)
        return tuple(breath_pockets)

    @staticmethod
    def _normalize_transition_pressure_domes(
        pressure_domes: tuple[PressureDome, ...] | list[PressureDome],
        valid_rect,
    ) -> tuple[PressureDome, ...]:
        """Validate and normalize authored pressure-dome definitions."""
        if not isinstance(pressure_domes, (tuple, list)) or not 1 <= len(pressure_domes) <= 12:
            raise ValueError("Pressure system requires between 1 and 12 domes")
        dome_ids: set[str] = set()
        for item in pressure_domes:
            if (
                not isinstance(item, PressureDome)
                or not isinstance(item.id, str) or not item.id or item.id in dome_ids
                or (item.device_id is not None and (
                    not isinstance(item.device_id, str) or not item.device_id
                    or type(item.device_value) not in (bool, int, str)
                ))
            ):
                raise ValueError("Invalid pressure dome definition")
            valid_rect((item.x, item.y, item.width, item.height), "Pressure dome")
            dome_ids.add(item.id)
        return tuple(pressure_domes)

    def _commit_environment_transition(
        self,
        pressure_systems: tuple,
        surface_profile,
        breath_zone,
        breath_pockets,
        pressure_zone,
        pressure_domes,
    ) -> None:
        """Apply validated environment geometry as one final commit phase."""
        if surface_profile is not None:
            self.surface_system.profile = surface_profile
            self.surface_system.surface_y = surface_profile.waterline_y
        if self.breath_system is not None:
            if breath_zone is not None:
                self.breath_system.zone = breath_zone
            if breath_pockets is not None:
                self.breath_system.pockets = breath_pockets
        for system in pressure_systems:
            if pressure_zone is not None:
                system.zone = pressure_zone
            if pressure_domes is not None:
                system.domes = pressure_domes

    def _create_custom_movable_objects(self) -> MovableObjectSet | None:
        """Build the generic pushable-object simulation for custom-level data."""
        if not self.is_custom or not self.world.movable_objects:
            return None
        specs = []
        for item in self.world.movable_objects:
            stops = tuple((float(stop[0]), float(stop[1])) for stop in item.get("stops", ()))
            specs.append(ObjectSpec(
                id=str(item["id"]),
                w=float(item["w"]),
                h=float(item["h"]),
                bounds=tuple(float(value) for value in item["bounds"]),
                stops=stops,
                snap_radius=float(item.get("snap_radius", 34.0)),
                field_response_tags=frozenset(str(tag) for tag in item.get("field_response_tags", ())),
                initial_position=(float(item["x"]), float(item["y"])),
                requires=tuple(
                    (str(requirement["id"]), requirement.get("state", True))
                    for requirement in item.get("requires", ())
                ),
            ))
        fields = tuple(MagneticFieldSpec(
            id=str(item["id"]), controller_id=str(item["controller_id"]),
            x=float(item["x"]), y=float(item["y"]),
            radius=float(item["radius"]), strength=float(item["strength"]),
            object_ids=tuple(str(object_id) for object_id in item["object_ids"]),
            stop_radius=float(item.get("stop_radius", 18.0)),
            requires=tuple(
                (str(requirement["id"]), requirement.get("state", True))
                for requirement in item.get("requires", ())
            ),
        ) for item in self.world.movable_fields)
        return MovableObjectSet(specs, fields)

    def _update_custom_light_network(self) -> None:
        """Trace custom light rays against current movable-object positions."""
        if not isinstance(self.puzzle, CustomLevelPuzzle) or self.world.light_network is None:
            return
        obstacles = []
        for obstacle in self.world.light_network.get("obstacles", ()):
            object_id = str(obstacle.get("object_id", ""))
            if self.movable_objects is not None and object_id in self.movable_objects.specs:
                spec = self.movable_objects.specs[object_id]
                position = self.movable_objects.positions[object_id]
                obstacles.append({
                    "id": object_id,
                    "x": float(position["x"]) - spec.w / 2,
                    "y": float(position["y"]) - spec.h / 2,
                    "w": spec.w,
                    "h": spec.h,
                    "blocksLight": obstacle.get("blocksLight", True),
                })
            elif all(key in obstacle for key in ("x", "y", "w", "h")):
                obstacles.append(dict(obstacle))
        self.puzzle.update_light_network(obstacles)

    def _apply_custom_water_volumes(self, dt: float) -> None:
        """Advance authored custom basin surfaces and apply buoyancy/drag."""
        if not self.custom_water_volumes:
            return
        step = max(0.0, min(float(dt), 0.1))
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        for volume in self.custom_water_volumes:
            x, y = float(volume["x"]), float(volume["y"])
            width, height = float(volume["w"]), float(volume["h"])
            held = (
                volume.get("hold_device_id") is not None
                and _same_typed_state(
                    self.puzzle.states.get(str(volume["hold_device_id"])),
                    volume.get("hold_device_value", True),
                )
            )
            device_active = (
                volume.get("device_id") is None
                or _same_typed_state(
                    self.puzzle.states.get(str(volume["device_id"])),
                    volume.get("device_value", True),
                )
            )
            target = (
                float(volume.get("surface_y", y + height))
                if held else (
                    float(volume["target_y"])
                    if device_active
                    else float(volume.get("closed_target_y", y + height))
                )
            )
            surface = float(volume.get("surface_y", y + height))
            speed = max(0.0, float(volume.get("transition_speed", 0.0)))
            difference = target - surface
            if abs(difference) > 1e-9:
                surface += math.copysign(min(abs(difference), speed * step), difference)
            volume["surface_y"] = surface
            buoyancy = max(0.0, float(volume.get("buoyancy", 0.0)))
            drag = max(0.0, float(volume.get("drag", 0.0)))
            for actor in actors:
                if (actor is None or actor.x + actor.width <= x or actor.x >= x + width
                        or actor.y + actor.height <= surface or actor.y >= y + height):
                    continue
                submerged = max(0.0, min(1.0,
                    (actor.y + actor.height - max(actor.y, surface)) / actor.height))
                if submerged <= 0.0:
                    continue
                actor.vy = max(-260.0, min(260.0,
                    actor.vy - buoyancy * submerged * step))
                damping = math.exp(-drag * submerged * step)
                actor.vx *= damping
                actor.vy *= damping

    def _apply_custom_pressure_fields(self, dt: float) -> None:
        """Apply authored pressure fields and queue emitter bursts through cooldowns."""
        if not self.custom_pressure_fields and not self.custom_pressure_networks:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        if self.custom_pressure_fields:
            apply_pressure_fields(self.custom_pressure_fields, self.puzzle.states, actors, dt)
        step = max(0.0, float(dt))
        for index, runtime in enumerate(self.custom_pressure_networks):
            # Accept the original tuple representation for callers/tests that
            # construct the runtime without going through Game initialization.
            if isinstance(runtime, tuple) and len(runtime) == 3:
                device_id, network, cooldown = runtime
                runtime = CustomPressureNetworkRuntime(
                    str(device_id), True, network, cooldown=float(cooldown),
                )
                self.custom_pressure_networks[index] = runtime

            if runtime.just_fired:
                runtime.just_fired = False
            else:
                runtime.cooldown = max(0.0, runtime.cooldown - step)

            if runtime.device_id is None:
                if runtime.cooldown <= 0.0:
                    runtime.network.fire(actors)
                    runtime.cooldown = runtime.network.emitter.cooldown
                    runtime.just_fired = True
                continue

            active = _same_typed_state(
                self.puzzle.states.get(runtime.device_id), runtime.device_value,
            )
            if active and not runtime.active:
                runtime.warning = 0.35
                runtime.pending_burst = False
            elif not active:
                runtime.warning = 0.0
                runtime.pending_burst = False

            if active and runtime.warning > 0.0:
                runtime.warning = max(0.0, runtime.warning - step)
                if runtime.warning <= 1e-9:
                    runtime.warning = 0.0
                    runtime.pending_burst = True

            if active and runtime.pending_burst and runtime.cooldown <= 0.0:
                runtime.network.fire(actors)
                runtime.cooldown = runtime.network.emitter.cooldown
                runtime.pending_burst = False
                runtime.just_fired = True

            emitter_id = getattr(runtime.network.emitter, "id", None)
            state_key = str(emitter_id or runtime.device_id)
            self.custom_pressure_network_active[state_key] = active
            if runtime.warning > 0.0:
                self.custom_pressure_network_warnings[state_key] = runtime.warning
            else:
                self.custom_pressure_network_warnings.pop(state_key, None)
            runtime.active = active

    def _update_custom_currents(self, player: Player) -> None:
        """Apply authored custom current zones using the campaign's centre/overlap semantics."""
        if not self.is_custom:
            return
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        cx, cy = player.center_x, player.center_y
        px, py = float(player.x), float(player.y)
        pw, ph = float(player.width), float(player.height)
        for zone in self.current_zones:
            x, y = float(zone["x"]), float(zone["y"])
            width, height = float(zone["w"]), float(zone["h"])
            if zone.get("mode", "center") == "overlap":
                inside = _overlaps(px, py, pw, ph, x, y, width, height)
            else:
                inside = x <= cx <= x + width and y <= cy <= y + height
            if not inside:
                continue
            # Campaign current exclusions are point tests against the diver's
            # centre, not whole-body overlap tests. Keep the custom adapter's
            # semantics aligned so a diver can skim an exclusion boundary.
            if any(
                float(exclusion[0]) <= cx <= float(exclusion[0]) + float(exclusion[2])
                and float(exclusion[1]) <= cy <= float(exclusion[1]) + float(exclusion[3])
                for exclusion in zone.get("exclusions", ())
            ):
                continue
            if any(not _same_typed_state(
                self.puzzle.states.get(str(req["id"])), req.get("state", True),
            ) for req in zone.get("requires", ())):
                continue
            player.current_flow_x = float(zone["flow_x"])
            player.current_flow_y = float(zone["flow_y"])
            player.current_surf_multiplier = float(zone.get("surf_multiplier", 1.0))
            return
    def _step_custom_moving_platforms(self, delta_time: float) -> None:
        """Advance generic moving platforms and carry grounded divers with them."""
        moving = self.custom_moving_platforms
        if moving is None:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        riders: dict[int, tuple[str, tuple[float, float, float]]] = {}
        for actor in actors:
            for definition in moving.definitions:
                object_id = str(definition["id"])
                if moving.is_riding(actor, object_id):
                    riders[id(actor)] = (object_id, moving.transform_with_angle(object_id))
                    break

        moving.update(delta_time, actors, self.puzzle.states)
        new_platforms = moving.platforms()
        for definition, platform in zip(moving.definitions, new_platforms):
            object_id = str(definition["id"])
            previous_platform = self._custom_moving_platform_platforms.get(object_id)
            if previous_platform is not None:
                try:
                    self.active_platforms.remove(previous_platform)
                except ValueError:
                    pass
            self.active_platforms.append(platform)
            self._custom_moving_platform_platforms[object_id] = platform

        for actor in actors:
            ride = riders.get(id(actor))
            if ride is not None:
                object_id, previous = ride
                moving.carry(actor, object_id, previous)
        refresh = getattr(self.puzzle, "_refresh_completion", None)
        if callable(refresh):
            refresh()

    def _apply_custom_gravity_fields(self, delta_time: float) -> None:
        """Apply data-driven attract/repel fields to each custom-level diver."""
        if not self.is_custom or not self.gravity_fields:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        states = self.puzzle.states
        for field in self.gravity_fields:
            gate_id = field.get("gate_device")
            if gate_id is not None and not _same_typed_state(
                states.get(str(gate_id)), field.get("gate_state", True),
            ):
                continue
            polarity_id = field.get("polarity_device")
            if polarity_id is None:
                direction = 1.0
            else:
                polarity = states.get(str(polarity_id))
                if _same_typed_state(polarity, field.get("attract_state", 1)):
                    direction = 1.0
                elif _same_typed_state(polarity, field.get("repel_state", 2)):
                    direction = -1.0
                else:
                    continue
            x, y = float(field["x"]), float(field["y"])
            radius = float(field["radius"])
            strength = float(field["strength"])
            stop_radius = float(field.get("stop_radius", 0.0))
            dt = min(max(0.0, float(delta_time)), float(field.get("max_delta_time", 0.1)))
            for actor in actors:
                dx, dy = x - actor.center_x, y - actor.center_y
                distance = math.hypot(dx, dy)
                if distance <= stop_radius or distance >= radius or distance <= 1e-9:
                    continue
                acceleration = strength * (1.0 - distance / radius) * direction
                actor.vx = max(
                    -float(field.get("max_vx", 500.0)),
                    min(float(field.get("max_vx", 500.0)),
                        actor.vx + dx / distance * acceleration * dt),
                )
                actor.vy = max(
                    -float(field.get("max_vy", 500.0)),
                    min(float(field.get("max_vy", 500.0)),
                        actor.vy + dy / distance * acceleration * dt),
                )

    def _step_custom_movable_objects(self, dt: float) -> None:
        """Advance custom pushable objects and refresh their authored stop indices."""
        if self.movable_objects is None:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        solids = tuple(
            (platform.x, platform.y, platform.width, platform.height, platform.one_way)
            for platform in self.active_platforms
        )
        locked = frozenset(
            object_id for object_id, spec in self.movable_objects.specs.items()
            if any(not _same_typed_state(self.puzzle.states.get(device_id), expected)
                   for device_id, expected in spec.requires)
        )
        self.movable_object_stops = self.movable_objects.step(
            dt, actors, self.puzzle.states, solids=solids, locked=locked,
            field_active=lambda field: all(
                _same_typed_state(self.puzzle.states.get(device_id), expected)
                for device_id, expected in field.requires
            ),
            ecosystem_fields=self.ecosystem_fields,
            source_states=self.puzzle.states,
        )
        if isinstance(self.puzzle, CustomLevelPuzzle):
            self.puzzle.set_movable_object_stops(
                self.movable_object_stops, positions=self.movable_objects.positions,
            )

    def _resolve_movable_object_collisions(
        self, previous_positions: dict[int, tuple[float, float]],
    ) -> None:
        """Resolve post-swim contact against campaign and custom pushable objects."""
        object_sets: list[MovableObjectSet] = []
        for candidate in (
            self.movable_objects,
            getattr(self.puzzle, "objects", None),
            getattr(self.puzzle, "shell_objects", None),
            getattr(self.puzzle, "core_objects", None),
            getattr(self.puzzle, "crystal_objects", None),
            getattr(self.puzzle, "movable_objects", None),
        ):
            if isinstance(candidate, MovableObjectSet) and all(
                candidate is not found for found in object_sets
            ):
                object_sets.append(candidate)
        if not object_sets:
            return

        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        solids = tuple(
            (platform.x, platform.y, platform.width, platform.height, platform.one_way)
            for platform in self.active_platforms
        )
        states = getattr(self.puzzle, "states", {})
        current_stops = dict(self.movable_object_stops)
        for object_set in object_sets:
            locked = frozenset(
                object_id for object_id, spec in object_set.specs.items()
                if any(not _same_typed_state(states.get(device_id), expected)
                       for device_id, expected in spec.requires)
            )
            stops = object_set.resolve_player_collisions(
                actors, previous_positions, solids=solids, locked=locked,
            )
            current_stops.update(stops)
            if isinstance(self.puzzle, CustomLevelPuzzle) and object_set is self.movable_objects:
                self.puzzle.set_movable_object_stops(stops, positions=object_set.positions)
            elif isinstance(states, dict):
                # Keep discrete stop-state objectives in sync with the continuous
                # object position; derived plate occupancy is refreshed next tick.
                for object_id, stop in stops.items():
                    if object_id in states:
                        states[object_id] = stop
        self.movable_object_stops = current_stops

    def handle_shade_key(self, key_name: str) -> bool:
        """Dispatch remapped Norn's Shade actions for either diver."""
        if not self.shades:
            return False
        key = str(key_name).strip().lower()
        player_one_action = self.input.action_for_key(key)
        if player_one_action == "shade_record":
            self.toggle_shade_recording(0)
            return True
        if player_one_action == "shade_play":
            self.play_shade(0)
            return True
        if self.partner is None:
            return False
        player_two_action = self.partner_input.action_for_key(key)
        if player_two_action == "shade_record":
            self.toggle_shade_recording(1)
            return True
        if player_two_action == "shade_play":
            self.play_shade(1)
            return True
        return False

    def toggle_shade_recording(self, player_index: int = 0) -> bool:
        """Start or stop the selected player's independent Level 19 shade trace."""
        if not self.shades or type(player_index) is not int or player_index not in (0, 1):
            return False
        if player_index == 1 and self.partner is None:
            return False
        actor = self.player if player_index == 0 else self.partner
        shade = self.shades[player_index]
        if actor is None:
            return False
        if shade.is_recording:
            recorded = shade.stop_recording()
            self._set_message(
                f"Norn's Shade {player_index + 1} trace saved. "
                f"Press {self.input.bindings['shade_play'] if player_index == 0 else self.partner_input.bindings['shade_play']} to replay."
                if recorded else "Trace too short — record a longer route."
            )
            return recorded
        started = shade.start_recording(actor)
        if started:
            control = self.input.bindings["shade_record"] if player_index == 0 else self.partner_input.bindings["shade_record"]
            self._set_message(
                f"Recording Norn's Shade {player_index + 1}. Press {control} again to stop; "
                "interact with the memory sigil during the route."
            )
        return started

    def play_shade(self, player_index: int = 0) -> bool:
        """Replay the selected player's latest bounded Norn shade trace."""
        if not self.shades or type(player_index) is not int or player_index not in (0, 1):
            return False
        if player_index == 1 and self.partner is None:
            return False
        started = self.shades[player_index].start_playback()
        control = self.input.bindings["shade_play"] if player_index == 0 else self.partner_input.bindings["shade_play"]
        self._set_message(
            f"Norn's Shade {player_index + 1} is replaying."
            if started else f"Record and stop a route before replaying Norn's Shade {player_index + 1} ({control})."
        )
        return started

    def select_character(self, character_type: str) -> None:
        """Switch the current player to an existing authored character sheet."""
        if character_type not in SUPPORTED_CHARACTERS:
            raise ValueError(f"Unknown character type: {character_type}")
        self.player.character_type = character_type
        self._set_message(f"{character_type.title()} selected.")

    def update(self, delta_time: float) -> None:
        """Advance the world with fixed 1/60-second simulation steps."""
        if not self.running or self.level_complete:
            return

        dt = max(0.0, min(float(delta_time), MAX_FRAME_DELTA_SECONDS))
        self.elapsed_seconds += dt
        self.sonar_markers = [
            {**marker, "remaining": float(marker["remaining"]) - dt}
            for marker in self.sonar_markers if float(marker["remaining"]) > dt
        ]
        self.status_remaining = max(0.0, self.status_remaining - dt)
        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        self.freeze_seconds = max(0.0, self.freeze_seconds - dt)
        self.fall_recovery_seconds = max(0.0, self.fall_recovery_seconds - dt)
        self.partner_fall_recovery_seconds = max(0.0, self.partner_fall_recovery_seconds - dt)

        remaining = dt
        while remaining > 1e-9 and not self.level_complete:
            step = min(remaining, SIMULATION_STEP)
            self._step(step)
            remaining -= step

        self.camera.follow(
            self.player, self.partner,
            look_ahead_y=self.surface_system.camera_lookahead() if self.surface_system else 0.0,
            allow_above_world=self.surface_system is not None,
        )

    def snapshot_custom_ecosystem_state(self):
        """Return a save-ready checkpoint for custom school/companion/hunt state."""
        if not self.is_custom or not hasattr(self.puzzle, "snapshot_ecosystem_state"):
            raise ValueError("ecosystem checkpoints are available only for custom levels")
        players = tuple(player for player in (self.player, self.partner) if player is not None)
        if self.movable_objects is not None and isinstance(self.puzzle, CustomLevelPuzzle):
            stops = {
                object_id: nearest_stop(spec, self.movable_objects.positions[object_id])
                for object_id, spec in self.movable_objects.specs.items()
            }
            self.movable_object_stops = stops
            self.puzzle.set_movable_object_stops(
                stops, positions=self.movable_objects.positions,
            )
        snapshot = self.puzzle.snapshot_ecosystem_state(players)
        snapshot["movable_objects"] = (
            {
                object_id: {
                    "x": float(position["x"]), "y": float(position["y"]),
                }
                for object_id, position in sorted(self.movable_objects.positions.items())
            }
            if self.movable_objects is not None else None
        )
        return snapshot

    def restore_custom_ecosystem_state(self, snapshot):
        """Restore a custom ecosystem checkpoint against the current player roster."""
        if not self.is_custom or not hasattr(self.puzzle, "restore_ecosystem_state"):
            raise ValueError("ecosystem checkpoints are available only for custom levels")
        has_movable_positions = isinstance(snapshot, dict) and "movable_objects" in snapshot
        candidate_movable_positions = None
        if has_movable_positions:
            saved_positions = snapshot["movable_objects"]
            if self.movable_objects is None:
                if saved_positions is not None:
                    raise ValueError("custom ecosystem snapshot has movable objects for a level without them")
            else:
                specs = self.movable_objects.specs
                if not isinstance(saved_positions, dict) or set(saved_positions) != set(specs):
                    raise ValueError("custom ecosystem snapshot movable object IDs do not match this level")
                candidate_movable_positions = {}
                for object_id, spec in specs.items():
                    position = saved_positions[object_id]
                    if (not isinstance(position, dict) or set(position) != {"x", "y"}
                            or any(type(position.get(axis)) not in (int, float)
                                   or not math.isfinite(position[axis]) for axis in ("x", "y"))):
                        raise ValueError(f"custom ecosystem snapshot has an invalid movable object position: {object_id}")
                    x, y = float(position["x"]), float(position["y"])
                    min_x, max_x, min_y, max_y = spec.bounds
                    if not min_x <= x <= max_x or not min_y <= y <= max_y:
                        raise ValueError(f"custom ecosystem snapshot movable object {object_id!r} is outside its authored bounds")
                    candidate_movable_positions[object_id] = {"x": x, "y": y}
        players = tuple(player for player in (self.player, self.partner) if player is not None)
        self.puzzle.restore_ecosystem_state(snapshot, players)
        if self.movable_objects is not None:
            if has_movable_positions:
                self.movable_objects.positions = candidate_movable_positions
            else:
                # Older schema-1 checkpoints only stored legacy campaign root objects.
                saved_positions = getattr(self.puzzle, "campaign_object_positions", {})
                for object_id, position in saved_positions.items():
                    if object_id in self.movable_objects.positions:
                        self.movable_objects.positions[object_id] = {
                            "x": float(position[0]), "y": float(position[1]),
                        }
            # Magnet and ecosystem forces are transient; only authored object
            # positions and puzzle states survive a checkpoint restore.
            self.movable_objects.ecosystem_velocities.clear()
            self.movable_object_stops = {
                object_id: nearest_stop(spec, self.movable_objects.positions[object_id])
                for object_id, spec in self.movable_objects.specs.items()
            }
            self.puzzle.set_movable_object_stops(
                self.movable_object_stops, positions=self.movable_objects.positions,
            )

    def _step_custom_environment(self, dt: float) -> None:
        """Advance authored custom and puzzle-owned environmental runtimes."""
        if self.is_custom and hasattr(self.puzzle, "update_entities_current"):
            solid_occluders = tuple(
                (float(platform.x), float(platform.y), float(platform.width), float(platform.height))
                for platform in self.active_platforms if not platform.one_way
            )
            actors = (self.player, self.partner) if self.partner is not None else (self.player,)
            self.puzzle.update_entities_current(dt, actors, occluders=solid_occluders)
            self.puzzle.update_predator_prey(dt, occluders=solid_occluders)
        elif not self.is_custom and callable(getattr(self.puzzle, "update_entities_current", None)):
            self.puzzle.update_entities_current(dt)
        update_floe_runtime = getattr(self.puzzle, "update_floe_runtime", None)
        if callable(update_floe_runtime):
            riders = (self.player, self.partner) if self.partner is not None else (self.player,)
            update_floe_runtime(dt, riders)
        if self.custom_moving_platforms is not None:
            self._step_custom_moving_platforms(dt)
        self._sync_puzzle_geometry()
        update_currents = getattr(self.puzzle, "update_currents", None)
        if callable(update_currents):
            update_currents(self.player)
        self._update_custom_currents(self.player)
        self._apply_custom_water_volumes(dt)
        self._apply_custom_pressure_fields(dt)
        self._apply_custom_gravity_fields(dt)


    def _step_pressure_and_enemies(self, dt: float) -> None:
        """Advance pressure-depth and enemy collision runtimes."""
        if self.pressure_depth is not None:
            pressure = self.pressure_depth.update(self.player, dt, self.puzzle.states)
            if pressure["warning_started"]:
                self._set_message("HADAL CRUSH DEPTH — Find a powered pressure dome.")
            if pressure["damage"]:
                self._take_damage("depth pressure", self.player)
            if self.pressure_depth_partner is not None and self.partner is not None:
                partner_pressure = self.pressure_depth_partner.update(self.partner, dt, self.puzzle.states)
                if partner_pressure["warning_started"]:
                    self._set_message("PLAYER 2 — HADAL CRUSH DEPTH. Find a powered pressure dome.")
                if partner_pressure["damage"]:
                    self._take_damage("depth pressure", self.partner)

        active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
        for event in self.walkers.update(dt, active_players, self.active_platforms):
            if event.kind == "stomp":
                self._emit_audio_event("enemyDefeat")
                awards = self.add_score(SHOT_ENEMY_SCORE_AWARD)
                message = f"{event.enemy.type.title()} defeated by a stomp. +250 points."
                if awards:
                    message += " Extra life earned at " + ", ".join(f"{mark:,}" for mark in awards) + " points."
                self._set_message(message)
            elif event.kind == "contact":
                self._take_damage(event.enemy.type, event.player, amount=event.damage)
            elif event.kind == "projectile":
                self._take_damage("enemy projectile", event.player, amount=event.damage)


    def _step(self, dt: float) -> None:
        self.player.invulnerability_seconds = max(0.0, self.player.invulnerability_seconds - dt)
        self.partner_shoot_cooldown = max(0.0, self.partner_shoot_cooldown - dt)
        if self.partner is not None:
            self.partner.invulnerability_seconds = max(0.0, self.partner.invulnerability_seconds - dt)
        self._step_puzzle_runtime(dt)
        self._step_custom_environment(dt)
        collision_actors = (
            (self.player, self.partner) if self.partner is not None else (self.player,)
        )
        previous_actor_positions = {
            id(actor): (actor.x, actor.y) for actor in collision_actors
        }
        self._step_player_movement(dt)
        self._step_custom_movable_objects(dt)
        self._resolve_movable_object_collisions(previous_actor_positions)
        self._update_custom_light_network()
        if self.partner is not None:
            partner_ceiling = 0.0 if self.surface_system is not None else 48.0
            self.partner.y = max(partner_ceiling, self.partner.y)
            if self.partner.vy < 0 and self.partner.y <= partner_ceiling:
                self.partner.vy = 0.0
            self.partner.x = max(0.0, min(self.world.width - self.partner.width, self.partner.x))
        if hasattr(self.puzzle, "update_environment"):
            active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
            environmental_damage = self.puzzle.update_environment(active_players, dt)
            if isinstance(environmental_damage, (tuple, list)):
                for actor in environmental_damage:
                    self._take_damage("aurora frost exposure", actor)
            elif environmental_damage:
                self._take_damage("aurora frost exposure", self.player)
        self.player.kelp_anchor_launch_impulse = False

        # Match the source runtime's authored vertical ceiling and level bounds.
        player_ceiling = 0.0 if self.surface_system is not None else 48.0
        self.player.y = max(player_ceiling, self.player.y)
        if self.player.vy < 0 and self.player.y <= player_ceiling:
            self.player.vy = 0.0
        self.player.x = max(0.0, min(self.world.width - self.player.width, self.player.x))

        self._step_pressure_and_enemies(dt)
        self._update_shooting(dt)
        if self.partner is not None:
            self._update_partner_shooting(dt)
        self._update_projectiles(dt)
        self._try_sonar()
        self._try_calls()
        self._try_interact()
        if self.partner is not None:
            self._try_partner_sonar()
            self._try_calls(self.partner, self.partner_input, actor_index=1)
            self._try_interact(self.partner, self.partner_input, self.partner_interact_was_held)
            self.partner_interact_was_held = self.partner_input.is_down("interact")
        if self.shades:
            self.shades[0].record(dt, self.player)
            if self.partner is not None:
                self.shades[1].record(dt, self.partner)
        self._step_boss_runtime(dt)
        self.projectiles = [item for item in self.projectiles if item.alive]
        self._apply_hazards()
        self._apply_light_hazards()
        self._check_void_fall(self.player)
        if self.partner is not None:
            self._check_void_fall(self.partner)
        self._collect_items()
        self._check_exit()

    def _step_player_movement(self, dt: float) -> None:
        update_currents = getattr(self.puzzle, "update_currents", None)
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
                if callable(update_currents):
                    update_currents(self.partner)
                self._update_custom_currents(self.partner)
                partner_airborne = bool(self.surface_system and self.surface_system.state_for(1).airborne)
                if partner_airborne:
                    self.surface_system.update_airborne(self.partner, dt, 1)
                else:
                    previous_partner_top = self.partner.y
                    previous_partner_bottom = self.partner.y + self.partner.height
                    self.physics.update(self.partner, dt, self.partner_input, self.active_platforms)
                    if self.surface_system:
                        self.surface_system.update_after_swim(
                            self.partner, self.partner_input, dt, 1, previous_partner_bottom,
                            previous_top=previous_partner_top,
                        )
                if not partner_was_surfing and self.partner.is_surfing_current:
                    self._emit_audio_event("currentSurf")
        else:
            self.player.vx = 0.0
            self.player.vy = 0.0
            if self.partner is not None:
                self.partner.vx = self.partner.vy = 0.0

    def _step_puzzle_runtime(self, dt: float) -> None:
        """Advance puzzle, shade, breathing, and companion runtime state."""
        pressure_was_active = float(getattr(self.puzzle, "pressure_pulse_seconds", 0.0)) > 0
        update_adapter = _puzzle_update_adapter(self.puzzle)
        update_adapter(self, dt)
        update_boss_station = getattr(self.puzzle, "update_boss_station", None)
        if callable(update_boss_station):
            update_boss_station(dt, self.bosses.boss)
        pressure_is_active = float(getattr(self.puzzle, "pressure_pulse_seconds", 0.0)) > 0
        if not pressure_was_active and pressure_is_active:
            burst = getattr(self.puzzle, "enemy_pressure_burst", None)
            if burst is not None:
                self.walkers.apply_pressure_burst(
                    float(burst["x"]), float(burst["y"]), float(burst["radius"]),
                    tuple(burst["direction"]),
                    half_angle=float(burst["half_angle"]),
                    strength=float(burst["strength"]),
                )
        if self.shades:
            shade_actors = []
            for shade in self.shades:
                shade.update(dt, self.puzzle.interact_from_shade)
                if shade.actor is not None:
                    shade_actors.append(shade.actor)
            self.puzzle.update_shade_occupancy(shade_actors)
        if hasattr(self.puzzle, "update_diver_occupancy"):
            active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
            self.puzzle.update_diver_occupancy(active_players, dt)
        if self.breath_system is not None:
            actors = (self.player, self.partner) if self.partner is not None else (self.player,)
            for player_index, actor in enumerate(actors):
                breath = self.breath_system.update(actor, dt, player_index)
                if breath["warning_started"]:
                    self._set_message(f"DIVER {player_index + 1} AIR LOW — Find a marked breathing hole.")
                if breath["damage"]:
                    self._take_damage("under-ice air depletion", actor)
        if hasattr(self.puzzle, "update_companion"):
            previous_progress = self.puzzle.progress
            previous_hint = self.puzzle.last_hint
            # The diver who last commanded the companion owns its follow target.
            # Either local player can issue commands; the companion is simulated once.
            self.puzzle.update_companion(dt, self.player)
            if (
                (self.is_custom or getattr(self.puzzle, "show_companion_update_hints", False))
                and self.puzzle.last_hint != previous_hint
            ):
                self._set_message(self.puzzle.last_hint)
            if self.puzzle.progress != previous_progress and self.puzzle.completed:
                message = (
                    "The custom objective is complete. Swim to the exit."
                    if self.is_custom
                    else getattr(
                        self.puzzle,
                        "companion_completion_message",
                        "The companion objective is complete. Swim to the exit.",
                    )
                )
                self._set_message(message, 5.0)

    def _step_boss_runtime(self, dt: float) -> None:
        """Advance the active boss encounter and dispatch its gameplay events."""
        self._start_boss_if_ready()
        if self.is_bonus:
            if self.bonus_encounter is not None:
                previous_health = self.bonus_encounter.boss.health
                previous_defeated = self.bonus_encounter.boss.defeated
                active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
                for hit, actor in self.bonus_encounter.update(
                    dt, active_players, self.projectiles, self.world.width, self.world.height,
                    window_open=(True if self.is_boss_mode else self.puzzle.is_boss_vulnerable()),
                ):
                    self._take_damage(hit, actor)
                if self.bonus_encounter.boss.health < previous_health:
                    self._emit_audio_event("bossDamage")
                if self.bonus_encounter.boss.defeated and not previous_defeated:
                    self._emit_audio_event("bossDefeated")
                if self.is_boss_mode and self.bonus_encounter.defeated:
                    self.level_complete = True
                    self._set_message(f"{self.bonus_encounter.name} defeated!", 60.0)
            boss_events = []
        else:
            active_players = [self.player] + ([self.partner] if self.partner is not None else [])
            boss_events = self.bosses.update(
                dt, active_players, self.projectiles,
                world_width=self.world.width, world_height=self.world.height,
                spawn_minion=self._spawn_boss_minion,
                boss_vulnerable=(self.puzzle.is_boss_vulnerable() if hasattr(self.puzzle, "is_boss_vulnerable") else True),
            )
        for boss_event in boss_events:
            event, boss = boss_event
            if event == "projectile":
                self._take_damage(
                    f"{boss.name} attack",
                    boss_event.player,
                    amount=boss_event.damage,
                )
            elif event == "damaged":
                self._emit_audio_event("bossDamage")
            elif event == "defeating":
                self._set_message(f"{boss.name} defeated. Guardian is falling.", 3.0)
            elif event == "defeated":
                self._emit_audio_event("bossDefeated")
                if self.is_boss_mode:
                    self.level_complete = True
                    self._set_message(f"{boss.name} defeated!", 60.0)
                else:
                    self._set_message(f"{boss.name} defeated. Swim to the exit.", 5.0)
    

    def _emit_audio_event(self, name: str, **details: object) -> None:
        _append_bounded_event(self.audio_events, (name, details), MAX_AUDIO_EVENTS)

    def _set_message(self, message: str, duration: float = 2.4) -> None:
        self.status_message = message
        self.status_remaining = duration

    def _set_exit_hint(self, message: str) -> None:
        """Show an exit hint without replacing an active gameplay message."""
        if self.status_remaining <= 0 or self.status_message == message:
            self._set_message(message)

    def add_score(self, points: int | float) -> tuple[int, ...]:
        """Add shared run score and grant one life per crossed 10,000-point mark.

        The next milestone is derived from the current score rather than saved
        separately. Restored pre-feature snapshots therefore never replay a
        milestone that lies at or below their saved score.
        """
        if (
            isinstance(points, bool)
            or not isinstance(points, (int, float))
            or not math.isfinite(points)
            or points < 0
            or points > MAX_SCORE_INCREMENT
        ):
            raise ValueError(
                f"Score must be a finite non-negative number no greater than "
                f"{MAX_SCORE_INCREMENT}."
            )

        added = math.floor(points)
        previous_score = self.score
        self.score += added
        first_milestone = previous_score // SCORE_LIFE_THRESHOLD + 1
        milestone_count = (
            self.score // SCORE_LIFE_THRESHOLD
            - previous_score // SCORE_LIFE_THRESHOLD
        )
        awards = tuple(
            milestone_number * SCORE_LIFE_THRESHOLD
            for milestone_number in range(
                first_milestone, first_milestone + milestone_count,
            )
        )
        self.lives = min(MAX_LIVES, self.lives + milestone_count)
        for milestone in awards:
            self._emit_audio_event(
                "bonusLife", source="score-milestone", threshold=milestone,
            )
        return awards

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus or self.is_tide_trial:
            return
        if self.is_custom:
            for field_id, platform in self._custom_kelp_gate_platforms.items():
                blocked = self.puzzle.kelp_gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        geometry_sync = _PUZZLE_GEOMETRY_SYNC.get(type(self.puzzle))
        if geometry_sync is not None:
            geometry_sync(self)

    def _try_calls(self, player: Player | None = None, controls: InputState | None = None, *, actor_index: int = 0) -> None:
        if self.is_tide_trial:
            return
        player = player or self.player
        controls = controls or self.input
        is_partner = actor_index == 1
        whistle_held = controls.is_down("call_whistle")
        pulse_held = controls.is_down("call_pulse")
        contact_held = controls.is_down("call_contact")
        whistle_previous = self.partner_call_whistle_was_held if is_partner else self.call_whistle_was_held
        pulse_previous = self.partner_call_pulse_was_held if is_partner else self.call_pulse_was_held
        contact_previous = self.partner_call_contact_was_held if is_partner else self.call_contact_was_held
        emit_call = getattr(self.puzzle, "emit_call", None)

        def send_call(call: str, fallback_message: str) -> bool:
            previous_hint = self.puzzle.last_hint
            # Call audio and the generic pulse response are player actions in
            # every mode. Puzzle-specific listeners opt in through emit_call.
            if callable(emit_call) and not emit_call(player, call, actor_index):
                return False
            if call == "pulse":
                self.walkers.apply_call_pulse(player.center_x, player.center_y)
            if call == "contact":
                other_player = self.player if is_partner else self.partner
                if other_player is not None and math.hypot(
                    other_player.center_x - player.center_x,
                    other_player.center_y - player.center_y,
                ) <= CONTACT_CALL_RANGE:
                    record_response = getattr(self.puzzle, "record_contact_response", None)
                    if callable(record_response):
                        record_response(other_player, 1 - actor_index)
                    self._emit_audio_event(
                        "call", call="contact", pitch=0.92,
                        source_x=player.center_x, listener_x=other_player.center_x,
                        pan_range=CONTACT_CALL_RANGE,
                    )
            if call == "contact":
                self._emit_audio_event(
                    "call", call=call, pitch=0.92 if self.partner is not None else 1.0,
                    source_x=player.center_x, listener_x=player.center_x,
                    pan_range=CONTACT_CALL_RANGE,
                )
            else:
                self._emit_audio_event("call", call=call)
            hint = self.puzzle.last_hint
            self._set_message(hint if callable(emit_call) and hint != previous_hint else fallback_message)
            return True

        if whistle_held and not whistle_previous:
            send_call("whistle", "Whistle call sent.")
        if pulse_held and not pulse_previous:
            send_call("pulse", "Harmony pulse sent.")
        if contact_held and not contact_previous:
            send_call("contact", "Contact call sent.")
        if is_partner:
            self.partner_call_whistle_was_held = whistle_held
            self.partner_call_pulse_was_held = pulse_held
            self.partner_call_contact_was_held = contact_held
        else:
            self.call_whistle_was_held = whistle_held
            self.call_pulse_was_held = pulse_held
            self.call_contact_was_held = contact_held

    def _pulse_sonar(self, actor: Player, player_index: int) -> None:
        """Apply the same puzzle, radar, caption and journal sonar path to either diver."""
        self._emit_audio_event("sonar", **({"intensity": 0.72} if player_index else {}))
        hint = "Partner sonar pulse emitted." if player_index else "Sonar pulse emitted."
        if hasattr(self.puzzle, "sonar"):
            if isinstance(self.puzzle, (LevelSevenPuzzle, LevelFifteenPuzzle)):
                self.puzzle.sonar(actor, player_index=player_index)
            elif isinstance(self.puzzle, LevelTwentyOnePuzzle):
                self.puzzle.sonar(actor, boss_active=self.boss_started)
            else:
                self.puzzle.sonar(actor)
            hint = self.puzzle.last_hint or hint

        returns = self._capture_sonar_returns(actor)
        captions_enabled = self.accessibility.get("sonar_captions_enabled", True)
        self._record_journal_scan(actor)
        if captions_enabled and returns:
            captions = [
                sonar_caption(str(item["label"]), float(item["dx"]), float(item["dy"]), float(item["distance"]))
                for item in returns[:3]
            ]
            if len(returns) > 3:
                captions.append(f"{len(returns) - 3} more sonar returns")
            self._set_message("   ·   ".join(captions), 3.2)
        else:
            fallback = "Partner sonar pulse emitted." if player_index else "Sonar pulse emitted."
            self._set_message(
                hint if self.accessibility.get("sonar_hints", True) else fallback
            )

    def _try_sonar(self) -> None:
        held = self.input.is_down("sonar")
        if held and not self.sonar_was_held:
            self._pulse_sonar(self.player, 0)
        self.sonar_was_held = held

    def _capture_sonar_returns(self, actor: Player) -> list[dict[str, object]]:
        """Collect revealed authored devices for captions, positional ticks and edge markers."""
        devices = getattr(self.puzzle, "devices", ())
        revealed = getattr(self.puzzle, "revealed", set())
        sonar_range = max(1.0, float(getattr(self.puzzle, "sonar_range", 800.0)))
        origin_x, origin_y = actor.center_x, actor.center_y
        returns: list[dict[str, object]] = []
        markers: list[dict[str, object]] = []
        for device in devices:
            device_id = str(getattr(device, "id", ""))
            if not getattr(device, "hidden", False) or device_id not in revealed:
                continue
            if getattr(self.puzzle, "states", {}).get(device_id) is True:
                continue
            x, y = float(device.x), float(device.y)
            dx, dy = x - origin_x, y - origin_y
            distance = math.hypot(dx, dy)
            if distance > sonar_range:
                continue
            label = str(getattr(device, "label", device_id.replace("-", " ").title()))
            item = {"id": device_id, "label": label, "x": x, "y": y,
                    "dx": dx, "dy": dy, "distance": distance}
            returns.append(item)
            markers.append({"id": device_id, "label": label, "x": x, "y": y,
                            "distance": distance, "remaining": 3.2})
            if self.accessibility.get("sound_radar_enabled", True):
                self._emit_audio_event(
                    "sonarReturn", source_x=x, listener_x=origin_x,
                    pan_range=max(260.0, sonar_range), distance=distance,
                    intensity=max(0.18, 1.0 - distance / sonar_range),
                )
        if markers:
            existing = {str(marker["id"]): marker for marker in self.sonar_markers}
            existing.update({str(marker["id"]): marker for marker in markers})
            self.sonar_markers = list(existing.values())
        returns.sort(key=lambda item: float(item["distance"]))
        return returns

    def _record_journal_scan(self, actor: Player) -> None:
        """Record the nearest undiscovered catalogue target inside one sonar pulse."""
        if self.is_tide_trial:
            return
        active_boss = self.bonus_encounter.boss if self.is_bonus and self.bonus_encounter is not None else self.bosses.boss
        guardians = (active_boss,) if active_boss is not None else ()
        origin = (actor.x + actor.width / 2, actor.y + actor.height / 2)
        result = nearest_species(self.walkers.enemies, guardians, origin, self.journal_discovered, radius=JOURNAL_SCAN_RADIUS, ambient=self.world.decorations)
        if result is None:
            return
        species, _distance = result
        if species[0] not in self.journal_discovered:
            self.journal_discovered.add(species[0])
            _append_bounded_event(
                self.journal_events,
                {"id": species[0], "name": species[1], "kind": species[3]},
                MAX_JOURNAL_EVENTS,
            )
            self._set_message(f"Journal entry recorded: {species[1]}.")


    def _start_boss_if_ready(self) -> None:
        if self.boss_arena is None or self.boss_started:
            return
        if not self.puzzle.completed and not (self.is_custom and self.custom_objective.get("type") == "defeat_boss"):
            return
        arena_x, _, _, _ = self.boss_arena
        active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
        if not any(player.x + player.width >= arena_x for player in active_players):
            return
        if self.is_bonus:
            self.bonus_encounter = EchoEncounter(self.bonus_stage, self.boss_arena, self.difficulty)
            name = self.bonus_encounter.name
        else:
            self.bosses.spawn(self.world.boss_id, self.difficulty, self.boss_arena)
            name = self.bosses.boss.name
        self.boss_started = True
        if isinstance(self.puzzle, LevelEighteenPuzzle):
            self.puzzle.update_boss_station(0.0, self.bosses.boss)
        active_boss_id = self.bonus_encounter.boss.id if self.is_bonus else self.bosses.boss.id
        self._emit_audio_event("bossStarted", boss_id=active_boss_id)
        self._set_message(f"{name} has entered the arena.", 4.0)

    def _spawn_boss_minion(self, enemy_type: str, x: float, y: float):
        if self.boss_arena is None:
            return None
        arena_x, _, arena_width, _ = self.boss_arena
        return self.walkers.spawn_minion(
            enemy_type, x, y, (arena_x + 8, arena_x + arena_width - 8)
        )

    def _try_interact(self, player: Player | None = None, controls: InputState | None = None, was_held: bool | None = None) -> None:
        player = player or self.player
        controls = controls or self.input
        is_partner = player is not self.player
        previous = self.partner_interact_was_held if is_partner else self.interact_was_held
        if was_held is not None:
            previous = was_held
        held = controls.is_down("interact")
        if hasattr(self.puzzle, "update_anchor") and self.puzzle.update_anchor(player, held):
            if is_partner:
                self.partner_interact_was_held = held
            else:
                self.interact_was_held = held
            if self.puzzle.last_hint:
                self._set_message(self.puzzle.last_hint)
            return
        self.puzzle.nearest(player)
        if held and not previous:
            before = self.puzzle.progress
            message = self.puzzle.interact(player)
            after = self.puzzle.progress
            interaction_id = getattr(self.puzzle, "last_interaction_id", None)
            if self.shades and interaction_id:
                player_index = 1 if is_partner else 0
                self.shades[player_index].record_interaction(interaction_id)
            self._set_message(message)
            if after != before and self.puzzle.completed:
                message = (
                    f"{self.tide_trial['title']} complete. Swim to the exit."
                    if self.is_tide_trial
                    else f"Echo {self.bonus_stage} route restored. Enter the empowered guardian arena."
                    if self.is_bonus
                    else "The custom objective is complete. Swim to the exit."
                    if self.is_custom
                    else campaign_completion_message(self.puzzle)
                )
                self._set_message(message, 5.0)
        if not is_partner:
            self.interact_was_held = held

    def _try_partner_sonar(self) -> None:
        if self.partner is None:
            return
        held = self.partner_input.is_down("sonar")
        if held and not self.partner_sonar_was_held:
            self._pulse_sonar(self.partner, 1)
        self.partner_sonar_was_held = held

    def _fire(self, player: Player) -> None:
        """Create the shared single- or double-seedshot pattern for one diver."""
        self._emit_audio_event("shoot")
        x = player.x + player.width + 2 if player.facing > 0 else player.x - 10
        y = player.y + player.height * 0.48
        velocity_x = PROJECTILE_SPEED * player.facing
        if player.double_shot:
            self.projectiles.append(Projectile(x, y - 3, velocity_x, -PROJECTILE_SPREAD_SPEED))
            self.projectiles.append(Projectile(x, y + 3, velocity_x, PROJECTILE_SPREAD_SPEED))
        else:
            self.projectiles.append(Projectile(x, y, velocity_x))

    def _update_player_shooting(
        self, player: Player, controls: InputState, cooldown_attribute: str,
    ) -> None:
        """Apply the same input edge, cooldown and firing path to either diver."""
        if not controls.is_down("shoot") or getattr(self, cooldown_attribute) > 0:
            return
        setattr(self, cooldown_attribute, PLAYER_SHOT_COOLDOWN_SECONDS)
        self._fire(player)

    def _update_partner_shooting(self, dt: float) -> None:
        if self.partner is None:
            return
        self._update_player_shooting(
            self.partner, self.partner_input, "partner_shoot_cooldown",
        )

    def _update_shooting(self, dt: float) -> None:
        self._update_player_shooting(
            self.player, self.input, "shoot_cooldown",
        )

    def _update_projectiles(self, dt: float) -> None:
        for projectile in self.projectiles:
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            if projectile.x < 0 or projectile.x > self.world.width:
                self._emit_audio_event("seedshotRetract")
                projectile.alive = False
                continue

            if self.is_bonus and self.puzzle.activate_projectile(projectile.x, projectile.y):
                self._emit_audio_event("seedshotGrow")
                projectile.alive = False
                self._set_message(self.puzzle.last_hint)
                continue

            device = next(
                (
                    item for item in self.puzzle.devices
                    if item.shootable
                    and math.hypot(projectile.x - item.x, projectile.y - item.y) <= 32
                ),
                None,
            )
            if device:
                self._emit_audio_event("seedshotGrow")
                activate = getattr(self.puzzle, "activate_shootable", None)
                if callable(activate):
                    activate(device.id)
                    if self.puzzle.last_hint:
                        self._set_message(self.puzzle.last_hint)
                projectile.alive = False
                continue

            hit, defeated = self.walkers.hit_by_projectile(
                projectile.x, projectile.y, projectile.radius
            )
            if hit:
                projectile.alive = False
                if defeated:
                    self._emit_audio_event("enemyDefeat")
                    awards = self.add_score(SHOT_ENEMY_SCORE_AWARD)
                    message = "Enemy defeated. +250 points."
                    if awards:
                        message += " Extra life earned at " + ", ".join(f"{mark:,}" for mark in awards) + " points."
                    self._set_message(message)

        self.projectiles = [item for item in self.projectiles if item.alive]

    def _collect_items(self) -> None:
        players = [self.player] + ([self.partner] if self.partner is not None else [])
        for item in self.world.collectibles:
            if item.id in self.collected_ids:
                continue
            collector = next((
                player for player in players
                if _overlaps(player.x, player.y, player.width, player.height, item.x, item.y, PICKUP_COLLISION_SIZE, PICKUP_COLLISION_SIZE)
            ), None)
            if collector is None:
                continue
            self.collected_ids.add(item.id)
            if self.is_custom:
                self.puzzle.collect(item)
            if item.kind == "powerup":
                self._emit_audio_event("powerUp")
                self._apply_power_up(item.power_up or "", collector)
            elif item.kind == "life":
                self._emit_audio_event("bonusLife")
                self.lives = min(MAX_LIVES, self.lives + 1)
                self._set_message("Bonus life collected.")
            elif item.kind == "checkpoint":
                self._emit_audio_event("checkpoint")
                self.checkpoint = (item.x, item.y - collector.height)
                self._set_message("Checkpoint activated.")
            elif item.kind == "badge":
                self.badges.add(self.world.number)
                self._set_message(f"{self.world.world_name} badge collected.")
            elif item.kind == "pearl":
                self.add_score(PEARL_SCORE_AWARD)
                self._set_message("Pearl clam collected. +500 points!")

    def _set_size(self, scale: float) -> None:
        player = self.player
        feet = player.y + player.height
        player.size_scale = max(0.65, min(2.25, float(scale)))
        player.y = feet - player.height

    def _apply_power_up(self, power_up: str, player: Player | None = None) -> None:
        player = player or self.player
        current = player.active_power_up

        if power_up == "sea-berry":
            if current != "golden-krill":
                feet = player.y + player.height
                player.size_scale = 1.4
                player.y = feet - player.height
                player.jump_scale = 1.0
                player.active_power_up = "sea-berry"
            player.double_shot = False
        elif power_up == "golden-krill":
            feet = player.y + player.height
            player.size_scale = 1.8
            player.y = feet - player.height
            player.jump_scale = 1.35
            player.active_power_up = "golden-krill"
            player.double_shot = False
        elif power_up == "bubble-shell":
            if current not in ("sea-berry", "golden-krill", "double-shot"):
                player.active_power_up = "bubble-shell"
        elif power_up == "double-shot":
            player.double_shot = True
            player.active_power_up = "double-shot"
        else:
            return

        # Every power-up grants or refreshes one independent protection hit.
        player.protection_hits = 1
        self._set_message(f"{power_up.replace('-', ' ').title()} collected.")

    def _take_damage(self, source: str, player: Player | None = None, *, amount: int = 1) -> bool:
        if self.difficulty == "explorer":
            return False
        player = player or self.player
        if player.invulnerability_seconds > 0:
            return False

        if player.protection_hits > 0:
            player.protection_hits -= 1
            player.invulnerability_seconds = PROTECTION_INVULNERABILITY_SECONDS
            if player.protection_hits == 0 and player.active_power_up == "bubble-shell":
                player.active_power_up = None
            self._set_message("Bubble protection absorbed the hit.")
            return False

        player.invulnerability_seconds = PLAYER_DAMAGE_INVULNERABILITY_SECONDS
        player.vy = -230.0
        player.vx = -player.facing * 110.0
        damage = max(1, int(amount))
        self.lives = max(0, self.lives - damage)
        self._emit_audio_event("playerDamage")
        self._set_message(f"Hit by {source} ({damage}). Lives remaining: {self.lives}.")
        if self.lives <= 0:
            self._recover_at_checkpoint()
        return True

    def _apply_light_hazards(self) -> None:
        """Apply damage from active harmful light-beam segments to both divers."""
        players = [self.player] + ([self.partner] if self.partner is not None else [])
        for player in players:
            if player.invulnerability_seconds > 0:
                continue
            for segment in getattr(self.puzzle, "beam_segments", ()):
                if not segment.get("harmful"):
                    continue
                x1, y1 = segment["from"]
                x2, y2 = segment["to"]
                padding = max(0.0, float(segment.get("width", 0.0))) / 2
                if _segment_intersects_rect(
                    x1, y1, x2, y2,
                    player.x - padding, player.y - padding,
                    player.width + padding * 2, player.height + padding * 2,
                ):
                    self._take_damage(f"{segment.get('source', 'light beam')} hazard", player)
                    break

    def _apply_hazards(self) -> None:
        players = [self.player] + ([self.partner] if self.partner is not None else [])
        for player in players:
            if player.invulnerability_seconds > 0:
                continue
            for hazard in self.world.hazards:
                if _overlaps(player.x, player.y, player.width, player.height, hazard.x, hazard.y, hazard.width, hazard.height):
                    self._take_damage(hazard.id, player)
                    break

    def _clear_power_up(self) -> None:
        self._set_size(1.0)
        self.player.jump_scale = 1.0
        self.player.protection_hits = 0
        self.player.active_power_up = None
        self.player.double_shot = False
        if self.partner is not None:
            self.partner.size_scale = 1.0
            self.partner.jump_scale = 1.0
            self.partner.protection_hits = 0
            self.partner.active_power_up = None
            self.partner.double_shot = False

    def _place_at_supported_spawn(
        self, actor: Player, position: tuple[float, float],
    ) -> None:
        """Place one diver on the nearest supporting platform at a saved spawn."""
        x, saved_y = position
        # Match WorldSystem.#respawnAtStart: choose the first supporting platform
        # under the saved checkpoint/start position, then settle the diver on it.
        feet = saved_y + actor.height - 2
        supports = [
            platform for platform in self.world.platforms
            if x + actor.width > platform.x
            and x < platform.x + platform.width
            and platform.y >= feet
        ]
        support = min(supports, key=lambda platform: platform.y, default=None)
        if support is None:
            support = next(
                (
                    platform for platform in self.world.platforms
                    if not platform.one_way
                    and x + actor.width > platform.x
                    and x < platform.x + platform.width
                ),
                None,
            )
        actor.x = x
        actor.y = support.y - actor.height if support else saved_y
        actor.vx = actor.vy = 0.0
        actor.grounded = support is not None

    def _respawn(self, position: tuple[float, float], *, invulnerability: float, freeze: float) -> None:
        self._place_at_supported_spawn(self.player, position)
        self.player.invulnerability_seconds = invulnerability
        if self.breath_system is not None:
            self.breath_system.reset(0)
        if self.surface_system is not None:
            self.surface_system.reset(0)
        if self.pressure_depth is not None:
            self.pressure_depth.reset()
        self.freeze_seconds = freeze

    def _recover_at_checkpoint(self) -> None:
        self.deaths += 1
        self.lives = RECOVERY_LIVES
        self._clear_power_up()
        destination = self.checkpoint or self.world.start
        self._respawn(destination, invulnerability=RECOVERY_INVULNERABILITY_SECONDS, freeze=RECOVERY_FREEZE_SECONDS)
        if self.is_custom and self.custom_moving_platforms is not None:
            self.custom_moving_platforms.reset()
        if self.partner is not None:
            partner_x = min(self.world.width - self.partner.width, destination[0] + 82)
            self._place_at_supported_spawn(
                self.partner, (partner_x, destination[1]),
            )
            self.partner.invulnerability_seconds = RECOVERY_INVULNERABILITY_SECONDS
            self.partner.protection_hits = 0
            self.partner.active_power_up = None
            self.partner.size_scale = 1.0
            self.partner.jump_scale = 1.0
            self.partner.double_shot = False
            if self.breath_system is not None:
                self.breath_system.reset(1)
            if self.surface_system is not None:
                self.surface_system.reset(1)
            if self.pressure_depth_partner is not None:
                self.pressure_depth_partner.reset()
        if self.is_custom and hasattr(self.puzzle, "reset_runtime"):
            self.puzzle.reset_runtime()
            self.walkers.reset()
        if self.movable_objects is not None:
            self.movable_objects.reset()
        self.movable_object_stops.clear()
        self.projectiles.clear()
        self._set_message("Pod recovered at the checkpoint. Three lives restored.", 4.0)

    def _check_void_fall(self, player: Player | None = None) -> None:
        """Apply the shared fall penalty and respawn the diver who fell."""
        if self.difficulty == "explorer":
            return
        player = player or self.player
        is_partner = player is self.partner
        cooldown = self.partner_fall_recovery_seconds if is_partner else self.fall_recovery_seconds
        if player.y <= GROUND_Y + FALL_RECOVERY_MARGIN or cooldown > 0:
            return

        if self.surface_system is not None:
            self.surface_system.reset(1 if is_partner else 0)
        if self.breath_system is not None:
            self.breath_system.reset(1 if is_partner else 0)
        if is_partner and self.pressure_depth_partner is not None:
            self.pressure_depth_partner.reset()
        elif not is_partner and self.pressure_depth is not None:
            self.pressure_depth.reset()
        self.lives = max(0, self.lives - 1)
        self._emit_audio_event("playerDamage")
        if is_partner:
            self.partner_fall_recovery_seconds = RECOVERY_FREEZE_SECONDS
        else:
            self.fall_recovery_seconds = RECOVERY_FREEZE_SECONDS
        if self.lives <= 0:
            self._recover_at_checkpoint()
            return

        other_player = self.player if is_partner else self.partner
        other_cooldown = (
            self.fall_recovery_seconds if is_partner
            else self.partner_fall_recovery_seconds
        )
        if other_player is not None and other_player.grounded and other_cooldown <= 0:
            # Match the source co-op rule: a diver rejoins the other diver
            # when they are standing safely; otherwise use the level start.
            player.x, player.y = other_player.x, other_player.y
            player.vx = player.vy = 0.0
            player.grounded = True
            player.invulnerability_seconds = PLAYER_FALL_INVULNERABILITY_SECONDS
            self.freeze_seconds = max(self.freeze_seconds, RECOVERY_FREEZE_SECONDS)
        elif not is_partner:
            self._respawn(self.world.start, invulnerability=PLAYER_FALL_INVULNERABILITY_SECONDS, freeze=RECOVERY_FREEZE_SECONDS)
        else:
            self._place_at_supported_spawn(player, self.world.start)
            player.invulnerability_seconds = PLAYER_FALL_INVULNERABILITY_SECONDS
            self.freeze_seconds = max(self.freeze_seconds, RECOVERY_FREEZE_SECONDS)
        self._set_message(
            f"Player {2 if is_partner else 1} fell into the deep. Lives remaining: {self.lives}."
        )

    def _check_exit(self) -> None:
        if self.is_custom:
            self.puzzle.set_enemies_remaining(len(self.walkers.enemies))
            if self.world.boss_id and self.bosses.defeated:
                self.puzzle.boss_defeated()
        x, y, width, height = self.world.exit_bounds
        players = [self.player] + ([self.partner] if self.partner is not None else [])
        inside = [_overlaps(player.x, player.y, player.width, player.height, x, y, width, height) for player in players]
        if not all(inside):
            if any(inside):
                self._set_exit_hint("Both divers must reach the exit to finish together.")
            return
        if not self.puzzle.completed:
            solved, total = self.puzzle.progress
            self._set_exit_hint(f"The route is still sealed. Complete the puzzle objectives ({solved}/{total}).")
            return
        if self.is_bonus:
            if self.bonus_encounter is None or not self.bonus_encounter.defeated:
                self._set_exit_hint("The Echo guardian must be defeated before leaving the arena.")
                return
        elif self.world.boss_id and not self.bosses.defeated:
            self._set_exit_hint("The guardian must be defeated before leaving the arena.")
            return
        self.level_complete = True
        if self.is_bonus:
            completion = (
                "The Primordial Convergence is defeated — all seven realms are harmonized."
                if self.is_convergence
                else f"Echo {self.bonus_stage} complete — its empowered guardian has fallen."
            )
            self._set_message(completion, 60.0)
        else:
            self._set_message(f"{self.world.world_name} — Dive {self.world.number} complete.", 60.0)

    def stop(self) -> None:
        self.running = False
        self.input.release_all()
        self.partner_input.release_all()
