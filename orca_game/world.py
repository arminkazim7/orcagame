"""Authored campaign layout data ported from the archived javascript-final source.

Campaign layouts are ported individually. Unsupported levels fail explicitly
rather than silently presenting another stage's geometry as campaign content.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .config import GROUND_Y, WORLD_HEIGHT, WORLD_WIDTH
from .models import Platform
from .surface import SurfaceProfile, arctic_surface_profile

CAMPAIGN_START_X = 80
CAMPAIGN_START_Y_OFFSET = 48
CAMPAIGN_EXIT_Y_OFFSET = 90
CAMPAIGN_EXIT_WIDTH = 70
CAMPAIGN_EXIT_HEIGHT = 90
CAMPAIGN_EXIT_TRAILING_INSET = 110
PICKUP_WIDTH = 30
PICKUP_INSET = 12
SPAWN_INSET = 20
PICKUP_TRAILING_INSET = 42
SPAWN_TRAILING_INSET = 50
FLOOR_SEARCH_STEP = 20
CHECKPOINT_VERTICAL_OFFSET = 15
DOUBLE_SHOT_VERTICAL_OFFSET = 36
PICKUP_VERTICAL_OFFSET = 38
DOUBLE_SHOT_AUTHORED_X = 2400.0
BADGE_HALF_WIDTH = 15
MIN_PICKUP_HAZARD_CLEARANCE = 12

def _campaign_start_position() -> tuple[int, int]:
    return CAMPAIGN_START_X, GROUND_Y - CAMPAIGN_START_Y_OFFSET

def _campaign_exit_bounds(width: int) -> tuple[int, int, int, int]:
    return width - CAMPAIGN_EXIT_TRAILING_INSET, GROUND_Y - CAMPAIGN_EXIT_Y_OFFSET, CAMPAIGN_EXIT_WIDTH, CAMPAIGN_EXIT_HEIGHT


@dataclass(frozen=True, slots=True)
class Hazard:
    id: str
    kind: str
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True, slots=True)
class Decoration:
    kind: str
    x: float
    y: float
    scale: float = 1.0


@dataclass(frozen=True, slots=True)
class EnemySpawnPoint:
    x: float
    y: float
    platform_index: int
    enemy_type: str | None = None


@dataclass(frozen=True, slots=True)
class Collectible:
    id: str
    kind: str
    x: float
    y: float
    power_up: str | None = None


@dataclass(frozen=True, slots=True)
class TrenchLightSource:
    """Immutable PP-12 scenery light authored by a Deep Sea Trench level."""

    id: str
    x: float
    y: float
    radius: float
    kind: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.id, str) or not self.id
            or not isinstance(self.kind, str) or not self.kind
            or any(
                type(value) not in (int, float) or not math.isfinite(value)
                for value in (self.x, self.y, self.radius)
            )
            or self.radius <= 0
        ):
            raise ValueError("Invalid authored trench light source")


@dataclass(frozen=True, slots=True)
class CampaignLevel:
    number: int
    id: str
    name: str
    world_id: str
    world_name: str
    width: int
    height: int
    start: tuple[float, float]
    exit_bounds: tuple[float, float, float, float]
    background: tuple[str, str]
    theme: tuple[tuple[str, str], ...]
    platforms: tuple[Platform, ...]
    hazards: tuple[Hazard, ...]
    decorations: tuple[Decoration, ...]
    enemy_spawn_points: tuple[EnemySpawnPoint, ...]
    collectibles: tuple[Collectible, ...]
    boss_id: str | None = None
    surface_profile: SurfaceProfile | None = None
    puzzle_devices: tuple[dict, ...] = ()
    movable_objects: tuple[dict, ...] = ()
    movable_fields: tuple[dict, ...] = ()
    ecosystem_fields: tuple[dict, ...] = ()
    current_zones: tuple[dict, ...] = ()
    echo_surfaces: tuple[dict, ...] = ()
    sonar_range: float = 800.0
    light_network: dict | None = None
    breath_profile: dict | None = None
    pressure_profile: dict | None = None
    gravity_fields: tuple[dict, ...] = ()
    moving_platforms: tuple[dict, ...] = ()
    kelp_fields: tuple[dict, ...] = ()
    predator_prey: dict | None = None
    trench_lights: tuple[TrenchLightSource, ...] = ()


_CAMPAIGN_FLOOR_IDS = frozenset({
    "lagoon-start",
    "lagoon-mid",
    "reef-bed",
    "lagoon-end",
    "boss-approach",
    "reef-run",
    "arena-west",
    "boss-arena",
    "ruin-forecourt",
    "temple-steps",
    "sunken-plaza",
    "colossus-court",
    "pressure-gallery",
    "boss-sanctum",
    "broken-causeway",
    "temple-court",
    "vault-floor",
    "gallery-west",
    "gallery-centre",
    "collapsed-hall",
    "gallery-east",
    "trench-rim",
    "abyss-island",
    "blackwater-rock",
    "deep-shelf",
    "abyss-mouth",
    "shelf-one",
    "shelf-two",
    "shelf-three",
    "rift-edge",
    "rift-islands",
    "rift-bridge",
    "leviathan-floor",
    "kelp-bank",
    "kelp-clearing",
    "forest-floor",
    "grove-exit",
    "fern-bank",
    "root-crossing",
    "green-basin",
    "canopy-exit",
    "grove-entry",
    "living-bridge",
    "heart-clearing",
    "boss-grove",
    "ice-shore",
    "floe-one",
    "floe-two",
    "shelf-end",
    "frozen-cove",
    "ice-field",
    "blue-shelf",
    "ice-cavern",
    "final-shore",
    "ice-bridge",
    "frozen-arena",
    "orcalord-arena",
    "hadal-entry",
    "vent-field",
    "abyssal-shelf",
    "trench-floor",
    "midnight-rift",
    "sponge-garden",
    "vent-chasm",
    "abyss-gate",
    "abyss-threshold",
    "biolume-cavern",
    "leviathan-rise",
    "hadal-throne",
    "fjord-shore",
    "rune-bridge",
    "frozen-rootway",
    "valhalla-road",
    "yggdrasil-root",
    "bifrost-span",
    "frost-giant-court",
    "rune-cavern",
    "valhalla-gate",
    "storm-bifrost",
    "world-tree-court",
    "nordic-throne",
    "reef-west",
    "reef-east",
    "sandbar",
    "reef-gate",
})

def campaign_floors(
    level: CampaignLevel | tuple[Platform, ...],
) -> tuple[Platform, ...]:
    """Return explicitly authored bottom terrain, independent of platform dimensions.

    Accept either a complete campaign record or its platform tuple. The latter
    is used while campaign geometry is being transformed, before a replacement
    CampaignLevel has been constructed.
    """
    platforms = level.platforms if isinstance(level, CampaignLevel) else level
    return tuple(
        platform for platform in platforms
        if not platform.one_way and platform.id in _CAMPAIGN_FLOOR_IDS
    )


def validate_campaign_level(level: CampaignLevel) -> None:
    """Reject malformed authored campaign records before they reach runtime systems."""
    def finite_values(label: str, values: tuple[float, ...]) -> None:
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in values):
            raise ValueError(f"Campaign level {level.number} has invalid {label}")

    if type(level.number) is not int or not 1 <= level.number <= 21:
        raise ValueError("Campaign level number must be an integer from 1 to 21")
    for label, value in (("id", level.id), ("name", level.name),
                         ("world_id", level.world_id), ("world_name", level.world_name)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Campaign level {level.number} has invalid {label}")
    if type(level.width) is not int or type(level.height) is not int or level.width <= 0 or level.height <= 0:
        raise ValueError(f"Campaign level {level.number} has invalid dimensions")
    if len(level.start) != 2 or len(level.exit_bounds) != 4:
        raise ValueError(f"Campaign level {level.number} has invalid start or exit bounds")
    finite_values("start position", level.start)
    finite_values("exit bounds", level.exit_bounds)
    sx, sy = level.start
    ex, ey, ew, eh = level.exit_bounds
    if not (0 <= sx < level.width and 0 <= sy < level.height):
        raise ValueError(f"Campaign level {level.number} start is outside the level")
    if ew <= 0 or eh <= 0 or ex < 0 or ey < 0 or ex + ew > level.width or ey + eh > level.height:
        raise ValueError(f"Campaign level {level.number} exit is outside the level")

    identifiers = [level.id]
    for collection in (level.platforms, level.hazards, level.collectibles):
        identifiers.extend(item.id for item in collection)
    if any(not isinstance(identifier, str) or not identifier for identifier in identifiers):
        raise ValueError(f"Campaign level {level.number} contains an empty authored ID")
    if len(identifiers) != len(set(identifiers)):
        raise ValueError(f"Campaign level {level.number} contains duplicate authored IDs")

    for platform in level.platforms:
        finite_values("platform geometry", (platform.x, platform.y, platform.width, platform.height, platform.angle))
        if platform.width <= 0 or platform.height <= 0:
            raise ValueError(f"Campaign level {level.number} has a non-positive platform")
    for hazard in level.hazards:
        finite_values("hazard geometry", (hazard.x, hazard.y, hazard.width, hazard.height))
        if hazard.kind not in {"spikes", "vent"} or hazard.width <= 0 or hazard.height <= 0:
            raise ValueError(f"Campaign level {level.number} has an invalid hazard")
    for decoration in level.decorations:
        finite_values("decoration", (decoration.x, decoration.y, decoration.scale))
        if not decoration.kind or decoration.scale <= 0:
            raise ValueError(f"Campaign level {level.number} has an invalid decoration")
    for spawn in level.enemy_spawn_points:
        finite_values("enemy spawn", (spawn.x, spawn.y))
        if type(spawn.platform_index) is not int or not 0 <= spawn.platform_index < len(level.platforms):
            raise ValueError(f"Campaign level {level.number} has an invalid spawn platform index")
        if not level.platforms[spawn.platform_index].one_way:
            continue
        raise ValueError(f"Campaign level {level.number} spawn references a one-way platform")
    for item in level.collectibles:
        finite_values("collectible", (item.x, item.y))
        if item.kind not in {"powerup", "life", "checkpoint", "badge", "pearl"}:
            raise ValueError(f"Campaign level {level.number} has an invalid collectible kind")
        if (item.kind == "powerup") != (isinstance(item.power_up, str) and bool(item.power_up)):
            raise ValueError(f"Campaign level {level.number} has an invalid collectible power-up")

def _campaign_floor_platforms(platforms: tuple[Platform, ...]) -> tuple[Platform, ...]:
    """Return explicitly identified bottom terrain from an authored platform tuple."""
    return tuple(
        platform for platform in platforms
        if not platform.one_way and platform.id in _CAMPAIGN_FLOOR_IDS
    )


def _nearest_floor_support(
    authored_x: float,
    floors: tuple[Platform, ...],
    hazards: tuple[Hazard, ...] = (),
    *,
    enemy_spawn: bool = False,
    avoid_hazards: bool = False,
    pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
) -> tuple[Platform, float]:
    """Choose the closest supported point using the source campaign floor margins."""
    inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
    trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
    candidates: list[tuple[Platform, float, float, float]] = []

    for platform in floors:
        minimum_x = platform.x + inset
        maximum_x = platform.x + platform.width - trailing_inset
        if maximum_x < minimum_x:
            continue
        preferred_x = max(minimum_x, min(maximum_x, authored_x))
        positions = [preferred_x]
        position = minimum_x
        while position <= maximum_x:
            positions.append(position)
            position += FLOOR_SEARCH_STEP

        for x in positions:
            overlapping_hazards = tuple(
                hazard for hazard in hazards
                if (
                    platform.y - pickup_vertical_offset + PICKUP_WIDTH > hazard.y
                    and platform.y - pickup_vertical_offset < hazard.y + hazard.height
                )
            )
            hazard_clearance = min(
                (
                    hazard.x - (x + PICKUP_WIDTH) if x + PICKUP_WIDTH <= hazard.x
                    else x - (hazard.x + hazard.width) if x >= hazard.x + hazard.width
                    else -1
                )
                for hazard in overlapping_hazards
            ) if overlapping_hazards else float("inf")
            candidates.append((
                platform, x, abs(x - authored_x), hazard_clearance,
            ))

    if not candidates:
        raise ValueError("Campaign level has no solid bottom-floor support")

    safe = [
        candidate for candidate in candidates
        if not avoid_hazards or candidate[3] >= MIN_PICKUP_HAZARD_CLEARANCE
    ]
    if avoid_hazards and not safe:
        raise ValueError("No hazard-free bottom-floor support for campaign pickup")
    pool = safe
    support, x, _distance, _hazard_clearance = min(
        pool, key=lambda item: (item[2], -item[3]),
    )
    return support, x


def _checkpoint_position(
    authored_x: float,
    authored_y: float,
    platforms: tuple[Platform, ...],
) -> tuple[float, float]:
    """Place checkpoints on the nearest retained bottom-floor section."""
    del authored_y  # The source maps checkpoint pickups by horizontal proximity.
    support, supported_x = _nearest_floor_support(
        authored_x, _campaign_floor_platforms(platforms),
    )
    return supported_x, support.y - CHECKPOINT_VERTICAL_OFFSET


def _apply_swim_through_campaign_geometry(level: CampaignLevel) -> CampaignLevel:
    """Remove obsolete static ledges and settle normal pickups/spawns onto floor terrain."""
    platforms = tuple(platform for platform in level.platforms if not platform.one_way)
    floors = campaign_floors(platforms)
    if not floors:
        raise ValueError(f"Campaign level {level.number} has no retained bottom terrain")

    remapped_spawns = []
    for spawn in level.enemy_spawn_points:
        original_platform = (
            level.platforms[spawn.platform_index]
            if 0 <= spawn.platform_index < len(level.platforms) else None
        )
        if original_platform in floors:
            support = original_platform
            spawn_x = spawn.x
            if (
                spawn_x < support.x + SPAWN_INSET
                or spawn_x > support.x + support.width - SPAWN_TRAILING_INSET
            ):
                support, spawn_x = _nearest_floor_support(
                    spawn.x, floors, enemy_spawn=True,
                )
        else:
            support, spawn_x = _nearest_floor_support(
                spawn.x, floors, enemy_spawn=True,
            )
        remapped_spawns.append(replace(
            spawn, x=spawn_x, platform_index=platforms.index(support),
        ))

    badge_floor = floors[len(floors) // 2]
    remapped_collectibles = []
    for item in level.collectibles:
        if item.kind == "pearl":
            # Pearl clam locations are authored separately in the source runtime.
            remapped_collectibles.append(item)
            continue

        checkpoint = item.kind == "checkpoint"
        double_shot = item.kind == "powerup" and item.power_up == "double-shot"
        badge = item.kind == "badge"
        target_x = (
            badge_floor.x + badge_floor.width // 2 - BADGE_HALF_WIDTH
            if badge else DOUBLE_SHOT_AUTHORED_X if double_shot else item.x
        )
        vertical_offset = (
            CHECKPOINT_VERTICAL_OFFSET if checkpoint
            else DOUBLE_SHOT_VERTICAL_OFFSET if double_shot
            else PICKUP_VERTICAL_OFFSET
        )
        support, supported_x = _nearest_floor_support(
            target_x, floors, level.hazards,
            avoid_hazards=True,
            pickup_vertical_offset=vertical_offset,
        )
        remapped_collectibles.append(replace(
            item, x=supported_x, y=support.y - vertical_offset,
        ))

    return replace(
        level,
        platforms=platforms,
        enemy_spawn_points=tuple(remapped_spawns),
        collectibles=tuple(remapped_collectibles),
    )


def _create_coral_level_two() -> CampaignLevel:
    """Static authored Coral Coast Dive 2 layout from javascript-final:src/worlds/level-data.js (level 2)."""
    platforms = (
        Platform(0, 480, 620, 80, False, "lagoon-start"),
        Platform(780, 480, 880, 80, False, "lagoon-mid"),
        Platform(1820, 480, 840, 80, False, "reef-bed"),
        Platform(2820, 480, 1980, 80, False, "lagoon-end"),
        Platform(3350, 330, 20, 26, False, "garden-flee-light-baffle"),
        Platform(430, 410, 180, 18, True, "bubble-step"),
        Platform(780, 405, 170, 18, True, "pink-coral"),
        Platform(1190, 430, 220, 18, True, "shell-ridge"),
        Platform(1580, 401, 180, 18, True, "reef-crown"),
        Platform(1940, 422, 190, 18, True, "sandy-ledge"),
        Platform(2440, 406, 210, 18, True, "coral-fork"),
        Platform(2870, 429, 180, 18, True, "tide-pillar"),
        Platform(3230, 401, 210, 18, True, "reef-crown-2"),
        Platform(4140, 419, 240, 18, True, "exit-shelf"),
    )
    hazards = (
        Hazard("urchin-field", "spikes", 520, 458, 80, 22),
        Hazard("jelly-current", "vent", 1730, 420, 70, 60),
        Hazard("sharp-shells", "spikes", 2730, 458, 110, 22),
    )
    decorations = (
        Decoration("coral", 240, 470, 1.4),
        Decoration("fan", 1080, 470, 1.1),
        Decoration("shell", 2330, 470, 1.2),
        Decoration("coral", 3900, 470, 1.3),
        Decoration("coral-arch", 680, 470, 1.3),
        Decoration("reef-fan", 1450, 470, 1.4),
        Decoration("shell-bed", 2380, 270, 1.3),
        Decoration("coral-tower", 3300, 470, 1.5),
        Decoration("bubble-column", 4200, 250, 1.2),
        Decoration("friendly-reef-seahorse", 920, 285, 1.0),
        Decoration("friendly-bubble-ray", 3150, 335, 0.9),
        Decoration("friendly-reef-octopus", 2250, 285, 0.95),
    )
    spawns = (
        EnemySpawnPoint(300, 280, 0),
        EnemySpawnPoint(1100, 270, 1),
        EnemySpawnPoint(2450, 285, 2),
        EnemySpawnPoint(4500, 325, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(1800, 420, platforms)
    collectibles = [
        Collectible("sea-berry-2-1", "powerup", 960, 270, "sea-berry"),
        Collectible("golden-krill-2-2", "powerup", 2050, 325, "golden-krill"),
        Collectible("bubble-shell-2-3", "powerup", 3500, 415, "bubble-shell"),
        Collectible("life-2-4", "life", 3990, 410),
        Collectible("checkpoint-2-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-2", "badge", 2020, 384),
        # The source adds Double Shot on the nearest solid floor to x=2400.
        Collectible("double-shot-2", "powerup", 2400, 444, "double-shot"),
    ]
    return CampaignLevel(
        number=2, id="level-02", name="Coral Coast — Dive 2",
        world_id="coral-coast", world_name="Coral Coast",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#0b7189", "#43c6ac"),
        theme=(("terrain", "#a94f54"), ("trim", "#ffb36b"),
               ("accent", "#ff6f91"), ("detail", "#ffe0a8"), ("style", "coral")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=tuple(collectibles),
    )


def _create_coral_level_three() -> CampaignLevel:
    """Static authored Coral Coast Dive 3 approach and guardian arena."""
    platforms = (
        Platform(0, 480, 850, 80, False, "boss-approach"),
        Platform(1010, 480, 990, 80, False, "reef-run"),
        Platform(2160, 480, 980, 80, False, "arena-west"),
        Platform(3300, 480, 1500, 80, False, "boss-arena"),
        Platform(600, 429, 180, 18, True, "coral-stair-a"),
        Platform(970, 411, 180, 18, True, "coral-stair-b"),
        Platform(1390, 430, 210, 18, True, "reef-spine"),
        Platform(1800, 408, 190, 18, True, "reef-spine-2"),
        Platform(2260, 429, 220, 18, True, "arena-ledge"),
        Platform(2770, 411, 200, 18, True, "arena-pillar"),
        Platform(3200, 427, 190, 18, True, "arena-step"),
        Platform(3880, 411, 250, 18, True, "boss-overlook"),
        Platform(4310, 429, 220, 18, True, "boss-platform"),
    )
    hazards = (
        Hazard("arena-urchins", "spikes", 760, 458, 80, 22),
        Hazard("reef-vent", "vent", 2030, 420, 90, 60),
        Hazard("boss-urchins", "spikes", 3900, 458, 100, 22),
    )
    decorations = (
        Decoration("coral", 400, 470, 1.3),
        Decoration("fan", 1300, 470, 1.4),
        Decoration("coral", 2800, 470, 1.5),
        Decoration("shell", 4500, 470, 1.4),
        Decoration("coral-arch", 680, 470, 1.3),
        Decoration("reef-fan", 1450, 470, 1.4),
        Decoration("shell-bed", 2380, 270, 1.3),
        Decoration("coral-tower", 3300, 470, 1.5),
        Decoration("bubble-column", 4200, 250, 1.2),
        Decoration("friendly-reef-seahorse", 920, 285, 1.0),
        Decoration("friendly-bubble-ray", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(300, 335, 0),
        EnemySpawnPoint(1600, 360, 1),
        EnemySpawnPoint(2800, 305, 2),
        EnemySpawnPoint(4400, 350, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2150, 420, platforms)
    collectibles = (
        Collectible("sea-berry-3-1", "powerup", 680, 345, "sea-berry"),
        Collectible("golden-krill-3-2", "powerup", 1900, 280, "golden-krill"),
        Collectible("bubble-shell-3-3", "powerup", 3030, 345, "bubble-shell"),
        Collectible("life-3-4", "life", 4440, 410),
        Collectible("checkpoint-3-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-3", "badge", 2355, 391),
    )
    return CampaignLevel(
        number=3, id="level-03", name="Coral Coast — Dive 3",
        world_id="coral-coast", world_name="Coral Coast",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#0b7189", "#43c6ac"),
        theme=(("terrain", "#a94f54"), ("trim", "#ffb36b"),
               ("accent", "#ff6f91"), ("detail", "#ffe0a8"), ("style", "coral")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        boss_id="coral-warden",
    )


def _create_sunken_ruins_level_four() -> CampaignLevel:
    """Static authored Sunken Ruins Dive 1 layout from javascript-final:src/worlds/level-data.js (level 4)."""
    platforms = (
        Platform(0, 480, 720, 80, False, "ruin-forecourt"),
        Platform(880, 480, 850, 80, False, "broken-causeway"),
        Platform(1890, 480, 940, 80, False, "temple-court"),
        Platform(2990, 480, 1810, 80, False, "vault-floor"),
        Platform(410, 430, 220, 18, True, "fallen-column"),
        Platform(820, 408, 180, 18, True, "stone-stair"),
        Platform(1230, 429, 190, 18, True, "tablet"),
        Platform(1610, 400, 230, 18, True, "architrave"),
        Platform(2030, 424, 170, 18, True, "broken-pillar"),
        Platform(2510, 408, 220, 18, True, "statue-hand"),
        Platform(2940, 430, 190, 18, True, "temple-step"),
        Platform(3330, 401, 230, 18, True, "vault-arch"),
        Platform(4090, 422, 230, 18, True, "vault-ledge"),
    )
    hazards = (
        Hazard("floor-spikes", "spikes", 650, 458, 70, 22),
        Hazard("sand-trap", "vent", 1440, 420, 80, 60),
        Hazard("dart-trap", "spikes", 2780, 458, 120, 22),
    )
    decorations = (
        Decoration("pillar", 260, 470, 1.3),
        Decoration("urn", 1130, 470, 1.0),
        Decoration("statue", 2360, 470, 1.3),
        Decoration("pillar", 3750, 470, 1.5),
        Decoration("ruin-arch", 680, 470, 1.3),
        Decoration("broken-column", 1450, 470, 1.4),
        Decoration("mosaic", 2380, 270, 1.3),
        Decoration("statue", 3300, 470, 1.5),
        Decoration("sunken-vault", 4200, 250, 1.2),
        Decoration("ruin-fish-gold", 900, 300, 1.0),
        Decoration("ruin-fish-glass", 2_200, 245, 0.9),
        Decoration("ruin-fish-lantern", 3_700, 325, 0.85),
        Decoration("friendly-ruin-shrimp", 920, 285, 1.0),
        Decoration("friendly-ruin-turtle", 3150, 335, 0.9),
        Decoration("friendly-ruin-seahorse", 4050, 290, 0.95),
    )
    spawns = (
        EnemySpawnPoint(350, 270, 0),
        EnemySpawnPoint(1400, 255, 1),
        EnemySpawnPoint(2550, 280, 2),
        EnemySpawnPoint(4400, 335, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2060, 420, platforms)
    collectibles = (
        Collectible("sea-berry-4-1", "powerup", 540, 350, "sea-berry"),
        Collectible("golden-krill-4-2", "powerup", 1850, 255, "golden-krill"),
        Collectible("bubble-shell-4-3", "powerup", 3130, 350, "bubble-shell"),
        Collectible("life-4-4", "life", 3960, 410),
        Collectible("checkpoint-4-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("pearl-clam-4", "pearl", 1280, 382),
        Collectible("badge-4", "badge", 2100, 386),
    )
    return CampaignLevel(
        number=4, id="level-04", name="Sunken Ruins — Dive 1",
        world_id="sunken-ruins", world_name="Sunken Ruins",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#725a3a", "#d6b36a"),
        theme=(("terrain", "#746044"), ("trim", "#d9bb78"),
               ("accent", "#c8a96b"), ("detail", "#f3dfad"), ("style", "ruins")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )



def _create_sunken_ruins_level_five() -> CampaignLevel:
    """Static authored Sunken Ruins Dive 2 layout from javascript-final:src/worlds/level-data.js (level 5)."""
    platforms = (
        Platform(0, 480, 590, 80, False, "gallery-west"),
        Platform(750, 480, 970, 80, False, "gallery-centre"),
        Platform(1880, 480, 810, 80, False, "collapsed-hall"),
        Platform(2850, 480, 1950, 80, False, "gallery-east"),
        Platform(350, 417, 180, 18, True, "mosaic-step"),
        Platform(740, 435, 170, 18, True, "column-cap"),
        Platform(1170, 408, 210, 18, True, "frieze"),
        Platform(1580, 430, 190, 18, True, "statue-base"),
        Platform(1950, 398, 180, 18, True, "broken-roof"),
        Platform(2440, 424, 220, 18, True, "sarcophagus"),
        Platform(2860, 406, 190, 18, True, "stair-fragment"),
        Platform(3230, 429, 210, 18, True, "archway"),
        Platform(4140, 408, 230, 18, True, "treasure-ledge"),
    )
    hazards = (
        Hazard("cracked-floor", "spikes", 480, 458, 90, 22),
        Hazard("falling-sand", "vent", 1780, 420, 80, 60),
        Hazard("broken-stone", "spikes", 2600, 458, 90, 22),
    )
    decorations = (
        Decoration("urn", 200, 470, 1.1),
        Decoration("pillar", 1020, 470, 1.4),
        Decoration("statue", 2300, 470, 1.2),
        Decoration("urn", 3700, 470, 1.2),
        Decoration("ruin-arch", 680, 470, 1.3),
        Decoration("broken-column", 1450, 470, 1.4),
        Decoration("mosaic", 2380, 270, 1.3),
        Decoration("statue", 3300, 470, 1.5),
        Decoration("sunken-vault", 4200, 250, 1.2),
        Decoration("ruin-fish-gold", 520, 305, 0.95),
        Decoration("ruin-fish-glass", 1_720, 255, 1.0),
        Decoration("ruin-fish-lantern", 3_420, 325, 0.9),
        Decoration("friendly-ruin-shrimp", 920, 285, 1.0),
        Decoration("friendly-ruin-turtle", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(300, 355, 0),
        EnemySpawnPoint(1300, 350, 1),
        EnemySpawnPoint(2350, 270, 2),
        EnemySpawnPoint(3500, 285, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(1900, 420, platforms)
    collectibles = (
        Collectible("sea-berry-5-1", "powerup", 900, 365, "sea-berry"),
        Collectible("golden-krill-5-2", "powerup", 2010, 255, "golden-krill"),
        Collectible("bubble-shell-5-3", "powerup", 3400, 345, "bubble-shell"),
        Collectible("life-5-4", "life", 4020, 410),
        Collectible("checkpoint-5-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-5", "badge", 2025, 360),
        Collectible("double-shot-5", "powerup", 2400, 444, "double-shot"),
    )
    return CampaignLevel(
        number=5, id="level-05", name="Sunken Ruins — Dive 2",
        world_id="sunken-ruins", world_name="Sunken Ruins",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#725a3a", "#d6b36a"),
        theme=(("terrain", "#746044"), ("trim", "#d9bb78"),
               ("accent", "#c8a96b"), ("detail", "#f3dfad"), ("style", "ruins")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )



def _create_sunken_ruins_level_six() -> CampaignLevel:
    """Expanded Sunken Ruins Dive 3 layout with separated sanctuary stations."""
    platforms = (
        Platform(0, 480, 1_650, 80, False, "temple-steps"),
        Platform(1_800, 480, 1_900, 80, False, "sunken-plaza"),
        Platform(3_850, 480, 1_350, 80, False, "colossus-court"),
        Platform(5_350, 480, 1_050, 80, False, "pressure-gallery"),
        Platform(6_500, 480, 1_700, 80, False, "boss-sanctum"),
    )
    hazards = (
        Hazard("sun-darts", "spikes", 1_500, 458, 90, 22),
        Hazard("sand-jet", "vent", 3_700, 420, 80, 60),
        Hazard("sanctum-trap", "spikes", 5_100, 458, 100, 22),
    )
    decorations = (
        Decoration("pillar", 300, 470, 1.4),
        Decoration("statue", 1_250, 470, 1.5),
        Decoration("urn", 2_850, 470, 1.2),
        Decoration("pillar", 4_450, 470, 1.5),
        Decoration("ruin-arch", 2_000, 470, 1.3),
        Decoration("broken-column", 3_300, 470, 1.4),
        Decoration("mosaic", WORLD_WIDTH, 270, 1.3),
        Decoration("statue", 5_800, 470, 1.5),
        Decoration("sunken-vault", 7_400, 250, 1.2),
        Decoration("ruin-fish-gold", 850, 315, 1.0),
        Decoration("ruin-fish-glass", 3_250, 245, 1.0),
        Decoration("ruin-fish-lantern", 6_050, 320, 0.95),
        Decoration("friendly-ruin-shrimp", 920, 285, 1.0),
        Decoration("friendly-ruin-turtle", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(350, 350, 0),
        EnemySpawnPoint(2_400, 345, 1),
        EnemySpawnPoint(4_300, 275, 2),
        EnemySpawnPoint(7_450, 330, 4),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
    collectibles = (
        Collectible("sea-berry-6-1", "powerup", 650, 355, "sea-berry"),
        Collectible("golden-krill-6-2", "powerup", 2_000, 265, "golden-krill"),
        Collectible("bubble-shell-6-3", "powerup", 5_450, 350, "bubble-shell"),
        Collectible("life-6-4", "life", 7_300, 410),
        Collectible("checkpoint-6-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-6", "badge", 3_500, 442),
    )
    return CampaignLevel(
        number=6, id="level-06", name="Sunken Ruins — Dive 3",
        world_id="sunken-ruins", world_name="Sunken Ruins",
        width=8_200, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(8_200),
        background=("#725a3a", "#d6b36a"),
        theme=(("terrain", "#746044"), ("trim", "#d9bb78"),
               ("accent", "#c8a96b"), ("detail", "#f3dfad"), ("style", "ruins")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        boss_id="ruin-colossus",
    )


def _create_deep_trench_level_seven() -> CampaignLevel:
    """Static authored Deep Sea Trench Dive 1 layout from javascript-final:src/worlds/level-data.js (level 7)."""
    platforms = (
        Platform(0, 480, 690, 80, False, "trench-rim"),
        Platform(850, 480, 790, 80, False, "abyss-island"),
        Platform(1800, 480, 850, 80, False, "blackwater-rock"),
        Platform(2810, 480, 1990, 80, False, "deep-shelf"),
        Platform(420, 414, 180, 18, True, "rim-crystal-ledge"),
        Platform(920, 402, 190, 18, True, "abyss-step"),
        Platform(1280, 420, 190, 18, True, "spine-shelf"),
        Platform(1680, 390, 180, 18, True, "resonance-approach"),
        Platform(2050, 410, 210, 18, True, "memory-chamber-west"),
        Platform(2460, 400, 210, 18, True, "memory-chamber-east"),
        Platform(2940, 420, 190, 18, True, "deep-shelf-step"),
        Platform(3380, 402, 220, 18, True, "angler-ledge"),
        Platform(4140, 410, 240, 18, True, "vault-ledge"),
    )
    hazards = (
        Hazard("vent-1", "vent", 610, 420, 80, 60),
        Hazard("void-spines", "spikes", 1360, 458, 100, 22),
        Hazard("vent-2", "vent", 3000, 420, 90, 60),
    )
    decorations = (
        Decoration("crystal", 240, 470, 1.3),
        Decoration("vent", 1130, 470, 1.1),
        Decoration("crystal", 2320, 470, 1.5),
        Decoration("angler", 3750, 330, 1.3),
        Decoration("rift-spire", 680, 470, 1.3),
        Decoration("abyss-crystal", 1450, 470, 1.4),
        Decoration("rift-portal", 2380, 270, 1.3),
        Decoration("trench-rock", 3300, 470, 1.5),
        Decoration("angler-lantern", 4200, 250, 1.2),
        Decoration("friendly-abyss-jelly", 920, 285, 1.0),
        Decoration("friendly-echo-squid", 3150, 335, 0.9),
        Decoration("friendly-glass-eel", 2200, 300, 0.9),
    )
    spawns = (
        EnemySpawnPoint(300, 250, 0),
        EnemySpawnPoint(1300, 250, 1),
        EnemySpawnPoint(2600, 335, 2),
        EnemySpawnPoint(4400, 310, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(1960, 420, platforms)
    collectibles = (
        Collectible("sea-berry-7-1", "powerup", 900, 260, "sea-berry"),
        Collectible("golden-krill-7-2", "powerup", 1880, 320, "golden-krill"),
        Collectible("bubble-shell-7-3", "powerup", 3420, 315, "bubble-shell"),
        Collectible("life-7-4", "life", 4010, 410),
        Collectible("checkpoint-7-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("pearl-clam-7", "pearl", 1180, 382),
        Collectible("badge-7", "badge", 1980, 392),
    )
    return CampaignLevel(
        number=7, id="level-07", name="Deep Sea Trench — Echo Caverns",
        world_id="deep-sea-trench", world_name="Deep Sea Trench",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#090f32", "#33265f"),
        theme=(("terrain", "#33265f"), ("trim", "#9678d5"),
               ("accent", "#a88cff"), ("detail", "#d8caff"), ("style", "trench")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        trench_lights=(
            TrenchLightSource("trench-glowfish-west", 520, 300, 138, "glowfish"),
            TrenchLightSource("trench-glowfish-east", 2360, 270, 152, "glowfish"),
            TrenchLightSource("trench-glow-sponge", 4210, 250, 116, "sponge"),
        ),
    )


def _create_deep_trench_level_eight() -> CampaignLevel:
    """Static authored Deep Sea Trench level 8 layout from javascript-final:src/worlds/level-data.js (level 8)."""
    platforms = (
        Platform(0, 480, 560, 80, False, "abyss-mouth"),
        Platform(720, 480, 960, 80, False, "shelf-one"),
        Platform(1840, 480, 860, 80, False, "shelf-two"),
        Platform(2860, 480, 1940, 80, False, "shelf-three"),
    )
    hazards = (
        Hazard("pressure-vent", "vent", 450, 420, 90, 60),
        Hazard("crystal-teeth", "spikes", 1240, 458, 100, 22),
        Hazard("pressure-vent-2", "vent", 2930, 420, 90, 60),
    )
    decorations = (
        Decoration("crystal", 160, 470, 1.5),
        Decoration("angler", 960, 315, 1.1),
        Decoration("crystal", 2300, 470, 1.2),
        Decoration("vent", 3700, 470, 1.2),
        Decoration("rift-spire", 680, 470, 1.3),
        Decoration("abyss-crystal", 1450, 470, 1.4),
        Decoration("rift-portal", 2380, 270, 1.3),
        Decoration("trench-rock", 3300, 470, 1.5),
        Decoration("angler-lantern", 4200, 250, 1.2),
        Decoration("friendly-abyss-jelly", 920, 285, 1.0),
        Decoration("friendly-echo-squid", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(300, 340, 0),
        EnemySpawnPoint(1300, 325, 1),
        EnemySpawnPoint(2500, 260, 2),
        EnemySpawnPoint(4500, 260, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2040, 420, platforms)
    collectibles = (
        Collectible("sea-berry-8-1", "powerup", 730, 350, "sea-berry"),
        Collectible("golden-krill-8-2", "powerup", 2020, 255, "golden-krill"),
        Collectible("bubble-shell-8-3", "powerup", 3300, 345, "bubble-shell"),
        Collectible("life-8-4", "life", 3930, 410),
        Collectible("checkpoint-8-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("double-shot-8", "powerup", 2400, 444, "double-shot"),
        # javascript-final:src/worlds/level-data.js places the badge on the third solid floor segment.
        Collectible("badge-8", "badge", 2255, 442),
    )
    return CampaignLevel(
        number=8, id="level-08", name="Deep Sea Trench — Dive 2",
        world_id="deep-sea-trench", world_name="Deep Sea Trench",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#21134a", "#7950a8"),
        theme=(("terrain", "#33265f"), ("trim", "#9678d5"),
               ("accent", "#a88cff"), ("detail", "#d8caff"), ("style", "trench")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        trench_lights=(
            TrenchLightSource("abyss-glowfish-west", 960, 315, 142, "glowfish"),
            TrenchLightSource("abyss-glow-crystal", 2300, 300, 126, "crystal"),
            TrenchLightSource("abyss-glow-sponge", 4200, 250, 118, "sponge"),
        ),
    )



def _create_deep_trench_level_nine() -> CampaignLevel:
    """Static authored Deep Sea Trench level 9 layout from javascript-final:src/worlds/level-data.js (level 9)."""
    platforms = (
        Platform(0, 480, 760, 80, False, "rift-edge"),
        Platform(920, 480, 860, 80, False, "rift-islands"),
        Platform(1940, 480, 900, 80, False, "rift-bridge"),
        Platform(3000, 480, 1800, 80, False, "leviathan-floor"),
    )
    hazards = (
        Hazard("rift-vent", "vent", 680, 420, 90, 60),
        Hazard("rift-spikes", "spikes", 1490, 458, 100, 22),
        Hazard("rift-vent-2", "vent", 3130, 420, 90, 60),
    )
    decorations = (
        Decoration("crystal", 250, 470, 1.4),
        Decoration("angler", 1250, 315, 1.2),
        Decoration("crystal", 2460, 470, 1.5),
        Decoration("angler", 3830, 300, 1.4),
        Decoration("rift-spire", 680, 470, 1.3),
        Decoration("abyss-crystal", 1450, 470, 1.4),
        Decoration("rift-portal", 2380, 270, 1.3),
        Decoration("trench-rock", 3300, 470, 1.5),
        Decoration("angler-lantern", 4200, 250, 1.2),
        Decoration("friendly-abyss-jelly", 920, 285, 1.0),
        Decoration("friendly-echo-squid", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(300, 335, 0),
        EnemySpawnPoint(1400, 250, 1),
        EnemySpawnPoint(2700, 275, 2),
        EnemySpawnPoint(4450, 300, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2150, 420, platforms)
    collectibles = (
        Collectible("sea-berry-9-1", "powerup", 620, 345, "sea-berry"),
        Collectible("golden-krill-9-2", "powerup", 1920, 245, "golden-krill"),
        Collectible("bubble-shell-9-3", "powerup", 3260, 345, "bubble-shell"),
        Collectible("life-9-4", "life", 3980, 410),
        Collectible("checkpoint-9-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-9", "badge", 2375, 442),
    )
    return CampaignLevel(
        number=9, id="level-09", name="Deep Sea Trench — Dive 3",
        world_id="deep-sea-trench", world_name="Deep Sea Trench",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#21134a", "#7950a8"),
        theme=(("terrain", "#33265f"), ("trim", "#9678d5"),
               ("accent", "#a88cff"), ("detail", "#d8caff"), ("style", "trench")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        trench_lights=(
            TrenchLightSource("rift-glowfish-west", 1250, 315, 144, "glowfish"),
            TrenchLightSource("rift-glow-crystal", 2460, 280, 132, "crystal"),
            TrenchLightSource("rift-glowfish-east", 3830, 300, 148, "glowfish"),
        ),
        boss_id="abyss-emperor",
    )



def _create_kelp_forest_level_ten() -> CampaignLevel:
    """Static authored Kelp Forest level 10 layout from javascript-final:src/worlds/level-data.js (level 10)."""
    platforms = (
        Platform(0, 480, 740, 80, False, "kelp-bank"),
        Platform(900, 480, 900, 80, False, "kelp-clearing"),
        Platform(1960, 480, 820, 80, False, "forest-floor"),
        Platform(2940, 480, 1860, 80, False, "grove-exit"),
    )
    hazards = (
        Hazard("thorn-root", "spikes", 650, 458, 90, 22),
        Hazard("spore-vent", "vent", 1850, 420, 90, 60),
        Hazard("thorn-bed", "spikes", 2800, 458, 100, 22),
    )
    decorations = (
        Decoration("kelp", 260, 470, 1.6),
        Decoration("kelp", 1120, 470, 1.4),
        Decoration("flower", 2380, 470, 1.2),
        Decoration("kelp", 3900, 470, 1.8),
        Decoration("kelp-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("leaf-canopy", 2380, 270, 1.3),
        Decoration("vine-wall", 3300, 470, 1.5),
        Decoration("forest-flower", 4200, 250, 1.2),
        Decoration("friendly-kelp-seahorse", 920, 285, 1.0),
        Decoration("friendly-leaf-ray", 3150, 335, 0.9),
        Decoration("friendly-kelp-otter", 4050, 300, 1.0),
    )
    spawns = (
        EnemySpawnPoint(920, 265, 1),
        EnemySpawnPoint(1700, 365, 1),
        EnemySpawnPoint(2960, 255, 3),
        EnemySpawnPoint(4250, 330, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2140, 420, platforms)
    collectibles = (
        Collectible("sea-berry-10-1", "powerup", 912, 442, "sea-berry"),
        Collectible("golden-krill-10-2", "powerup", 2040, 442, "golden-krill"),
        Collectible("bubble-shell-10-3", "powerup", 3450, 442, "bubble-shell"),
        Collectible("life-10-4", "life", 3990, 442),
        Collectible("checkpoint-10-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("pearl-clam-10", "pearl", 1280, 382),
        Collectible("badge-10", "badge", 2355, 442),
    )
    return CampaignLevel(
        number=10, id="level-10", name="Kelp Forest — Dive 1",
        world_id="kelp-forest", world_name="Kelp Forest",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#075b4a", "#52b788"),
        theme=(("terrain", "#245b45"), ("trim", "#74b86a"),
               ("accent", "#a5d66d"), ("detail", "#d5f0a4"), ("style", "kelp")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )


def _create_kelp_forest_level_eleven() -> CampaignLevel:
    """Static authored Kelp Forest level 11 layout from javascript-final:src/worlds/level-data.js (level 11)."""
    platforms = (
        Platform(0, 480, 610, 80, False, "fern-bank"),
        Platform(770, 480, 940, 80, False, "root-crossing"),
        Platform(1870, 480, 900, 80, False, "green-basin"),
        Platform(2930, 480, 1870, 80, False, "canopy-exit"),
    )
    hazards = (
        Hazard("thorns-a", "spikes", 480, 458, 90, 22),
        Hazard("spore-bloom", "vent", 1440, 420, 80, 60),
        Hazard("thorns-b", "spikes", 2670, 458, 100, 22),
    )
    decorations = (
        Decoration("kelp", 180, 470, 1.8),
        Decoration("flower", 1030, 470, 1.4),
        Decoration("kelp", 2300, 470, 1.6),
        Decoration("flower", 3700, 470, 1.5),
        Decoration("kelp-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("leaf-canopy", 2380, 270, 1.3),
        Decoration("vine-wall", 3300, 470, 1.5),
        Decoration("forest-flower", 4200, 250, 1.2),
        Decoration("friendly-kelp-seahorse", 920, 285, 1.0),
        Decoration("friendly-leaf-ray", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(800, 355, 1),
        EnemySpawnPoint(1430, 270, 1),
        EnemySpawnPoint(3300, 350, 3),
        EnemySpawnPoint(4500, 275, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2050, 420, platforms)
    collectibles = (
        # javascript-final:src/worlds/level-data.js snaps pickups to safe solid-floor positions and adds the
        # world badge plus one Double Shot pickup in Level 11.
        Collectible("sea-berry-11-1", "powerup", 782, 442, "sea-berry"),
        Collectible("golden-krill-11-2", "powerup", 1940, 442, "golden-krill"),
        Collectible("bubble-shell-11-3", "powerup", 3500, 442, "bubble-shell"),
        Collectible("life-11-4", "life", 4020, 442),
        Collectible("checkpoint-11-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("double-shot-11", "powerup", 2400, 444, "double-shot"),
        Collectible("badge-11", "badge", 2305, 442),
    )
    return CampaignLevel(
        number=11, id="level-11", name="Kelp Forest — Dive 2",
        world_id="kelp-forest", world_name="Kelp Forest",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#075b4a", "#52b788"),
        theme=(("terrain", "#245b45"), ("trim", "#74b86a"),
               ("accent", "#a5d66d"), ("detail", "#d5f0a4"), ("style", "kelp")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )



def _create_kelp_forest_level_twelve() -> CampaignLevel:
    """Static authored Kelp Forest level 12 layout from javascript-final:src/worlds/level-data.js (level 12)."""
    platforms = (
        Platform(0, 480, 820, 80, False, "grove-entry"),
        Platform(980, 480, 890, 80, False, "living-bridge"),
        Platform(2030, 480, 880, 80, False, "heart-clearing"),
        Platform(3070, 480, 1730, 80, False, "boss-grove"),
    )
    hazards = (
        Hazard("thorn-a", "spikes", 700, 458, 90, 22),
        Hazard("spore-a", "vent", 1950, 420, 90, 60),
        Hazard("thorn-b", "spikes", 2920, 458, 100, 22),
    )
    decorations = (
        Decoration("kelp", 250, 470, 1.8),
        Decoration("flower", 1250, 470, 1.6),
        Decoration("root-tree", 2450, 470, 1.8),
        Decoration("kelp", 3850, 470, 1.9),
        Decoration("kelp-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("leaf-canopy", 2380, 270, 1.3),
        Decoration("vine-wall", 3300, 470, 1.5),
        Decoration("forest-flower", 4200, 250, 1.2),
        Decoration("friendly-kelp-seahorse", 920, 285, 1.0),
        Decoration("friendly-leaf-ray", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(730, 340, 0),
        EnemySpawnPoint(1300, 255, 1),
        EnemySpawnPoint(2860, 265, 2),
        EnemySpawnPoint(4260, 330, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2200, 420, platforms)
    collectibles = (
        Collectible("sea-berry-12-1", "powerup", 652, 442, "sea-berry"),
        Collectible("golden-krill-12-2", "powerup", 2042, 442, "golden-krill"),
        Collectible("bubble-shell-12-3", "powerup", 3260, 442, "bubble-shell"),
        Collectible("life-12-4", "life", 4010, 442),
        Collectible("checkpoint-12-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-12", "badge", 2455, 442),
    )
    return CampaignLevel(
        number=12, id="level-12", name="Kelp Forest — Dive 3",
        world_id="kelp-forest", world_name="Kelp Forest",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#075b4a", "#52b788"),
        theme=(("terrain", "#245b45"), ("trim", "#74b86a"),
               ("accent", "#a5d66d"), ("detail", "#d5f0a4"), ("style", "kelp")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        boss_id="kelp-guardian",
    )


def _create_arctic_ice_shelf_level_thirteen() -> CampaignLevel:
    """Static authored Arctic Ice Shelf level 13 layout from javascript-final:src/worlds/level-data.js (level 13)."""
    platforms = (
        Platform(0, 480, 700, 80, False, "ice-shore"),
        Platform(860, 480, 850, 80, False, "floe-one"),
        Platform(1870, 480, 900, 80, False, "floe-two"),
        Platform(2930, 480, 1870, 80, False, "shelf-end"),
    )
    hazards = (
        Hazard("ice-spikes-a", "spikes", 590, 458, 90, 22),
        Hazard("frost-vent", "vent", 1430, 420, 80, 60),
        Hazard("ice-spikes-b", "spikes", 2730, 458, 100, 22),
    )
    decorations = (
        Decoration("iceberg", 230, 470, 1.4),
        Decoration("snowflake", 1110, 220, 1.2),
        Decoration("iceberg", 2380, 470, 1.5),
        Decoration("seal", 3760, 430, 1.2),
        Decoration("ice-arch", 680, 470, 1.3),
        Decoration("glacier-spire", 1450, 470, 1.4),
        Decoration("frozen-cave", 2380, 270, 1.3),
        Decoration("ice-crystal", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-ice-seal", 920, 285, 1.0),
        Decoration("friendly-snow-jelly", 3150, 335, 0.9),
        Decoration("friendly-ice-penguin", 2200, 300, 0.95),
    )
    spawns = (
        EnemySpawnPoint(970, 250, 1),
        EnemySpawnPoint(1660, 260, 1),
        EnemySpawnPoint(3100, 340, 3),
        EnemySpawnPoint(4300, 315, 3),
    )
    collectibles = (
        Collectible("sea-berry-13-1", "powerup", 872, 442, "sea-berry"),
        Collectible("golden-krill-13-2", "powerup", 1940, 442, "golden-krill"),
        Collectible("bubble-shell-13-3", "powerup", 3450, 442, "bubble-shell"),
        Collectible("life-13-4", "life", 3990, 442),
        Collectible("checkpoint-13-5", "checkpoint", 2030, 465),
        Collectible("pearl-clam-13", "pearl", 1180, 382),
        Collectible("badge-13", "badge", 2305, 442),
    )
    return CampaignLevel(
        number=13, id="level-13", name="Arctic Ice Shelf — Dive 1",
        world_id="arctic-ice-shelf", world_name="Arctic Ice Shelf",
        width=WORLD_WIDTH, height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#2b6f9c", "#bde0fe"),
        theme=(("terrain", "#507d9a"), ("trim", "#c7efff"),
               ("accent", "#8ee7f5"), ("detail", "#f2fdff"), ("style", "arctic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles, surface_profile=arctic_surface_profile(),
    )



def _create_arctic_ice_shelf_level_fourteen() -> CampaignLevel:
    """Static authored Arctic Ice Shelf level 14 layout from javascript-final:src/worlds/level-data.js (level 14)."""
    platforms = (
        Platform(0, 480, 590, 80, False, "frozen-cove"),
        Platform(750, 480, 980, 80, False, "ice-field"),
        Platform(1890, 480, 820, 80, False, "blue-shelf"),
        Platform(2870, 480, 1930, 80, False, "ice-cavern"),
    )
    hazards = (
        Hazard("thin-ice", "spikes", 480, 458, 90, 22),
        Hazard("steam-vent", "vent", 1770, 420, 90, 60),
        Hazard("ice-teeth", "spikes", 2640, 458, 110, 22),
    )
    decorations = (
        Decoration("iceberg", 180, 470, 1.5), Decoration("seal", 1040, 430, 1.2),
        Decoration("snowflake", 2400, 200, 1.4), Decoration("iceberg", 3740, 470, 1.5),
        Decoration("ice-arch", 680, 470, 1.3), Decoration("glacier-spire", 1450, 470, 1.4),
        Decoration("frozen-cave", 2380, 270, 1.3), Decoration("ice-crystal", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-ice-seal", 920, 285, 1.0),
        Decoration("friendly-snow-jelly", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(500, 350, 0), EnemySpawnPoint(1945, 255, 2),
        EnemySpawnPoint(3150, 260, 3), EnemySpawnPoint(4450, 275, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2050, 420, platforms)
    collectibles = (
        Collectible("sea-berry-14-1", "powerup", 720, 350, "sea-berry"),
        Collectible("golden-krill-14-2", "powerup", 2020, 260, "golden-krill"),
        Collectible("bubble-shell-14-3", "powerup", 3390, 350, "bubble-shell"),
        Collectible("life-14-4", "life", 4010, 410),
        Collectible("checkpoint-14-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-14", "badge", 2355, 442),
    )
    return CampaignLevel(
        number=14, id="level-14", name="Arctic Ice Shelf — Dive 2",
        world_id="arctic-ice-shelf", world_name="Arctic Ice Shelf",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#2b6f9c", "#bde0fe"),
        theme=(("terrain", "#507d9a"), ("trim", "#c7efff"),
               ("accent", "#8ee7f5"), ("detail", "#f2fdff"), ("style", "arctic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles, surface_profile=arctic_surface_profile(),
    )



def _create_arctic_ice_shelf_level_fifteen() -> CampaignLevel:
    """Static authored Arctic Ice Shelf level 15 layout and Ice Leviathan arena."""
    platforms = (
        Platform(0, 480, 820, 80, False, "final-shore"),
        Platform(980, 480, 980, 80, False, "ice-bridge"),
        Platform(2120, 480, 820, 80, False, "frozen-arena"),
        Platform(3100, 480, 1700, 80, False, "orcalord-arena"),
    )
    hazards = (
        Hazard("final-spikes-a", "spikes", 700, 458, 100, 22),
        Hazard("frost-vent", "vent", 1950, 420, 90, 60),
        Hazard("final-spikes-b", "spikes", 2900, 458, 110, 22),
    )
    decorations = (
        Decoration("iceberg", 270, 470, 1.6), Decoration("snowflake", 1250, 200, 1.4),
        Decoration("seal", 2450, 430, 1.3), Decoration("iceberg", 3900, 470, 1.7),
        Decoration("ice-arch", 680, 470, 1.3), Decoration("glacier-spire", 1450, 470, 1.4),
        Decoration("frozen-cave", 2380, 270, 1.3), Decoration("ice-crystal", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-ice-seal", 920, 285, 1.0),
        Decoration("friendly-snow-jelly", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(1050, 330, 1), EnemySpawnPoint(1600, 255, 1),
        EnemySpawnPoint(3200, 265, 3), EnemySpawnPoint(4500, 310, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2150, 420, platforms)
    collectibles = (
        Collectible("sea-berry-15-1", "powerup", 700, 345, "sea-berry"),
        Collectible("golden-krill-15-2", "powerup", 2070, 250, "golden-krill"),
        Collectible("bubble-shell-15-3", "powerup", 3250, 350, "bubble-shell"),
        Collectible("life-15-4", "life", 4000, 410),
        Collectible("checkpoint-15-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-15", "badge", 2355, 442),
    )
    return CampaignLevel(
        number=15, id="level-15", name="Arctic Ice Shelf — Dive 3",
        world_id="arctic-ice-shelf", world_name="Arctic Ice Shelf",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#2b6f9c", "#bde0fe"),
        theme=(("terrain", "#507d9a"), ("trim", "#c7efff"),
               ("accent", "#8ee7f5"), ("detail", "#f2fdff"), ("style", "arctic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles, surface_profile=arctic_surface_profile(),
        boss_id="ice-leviathan",
    )





def _create_hadal_depths_level_sixteen() -> CampaignLevel:
    """Static authored Hadal Depths Dive 1 layout from javascript-final:src/worlds/level-data.js (level 16)."""
    platforms = (
        Platform(0, 480, 720, 80, False, "hadal-entry"),
        Platform(880, 480, 900, 80, False, "vent-field"),
        Platform(1940, 480, 900, 80, False, "abyssal-shelf"),
        Platform(3000, 480, 1800, 80, False, "trench-floor"),
    )
    hazards = (
        Hazard("hadal-vent-a", "vent", 650, 420, 90, 60),
        Hazard("hadal-spines", "spikes", 1450, 458, 100, 22),
        Hazard("hadal-vent-b", "vent", 2860, 420, 100, 60),
    )
    decorations = (
        Decoration("crystal", 220, 470, 1.6), Decoration("angler", 1030, 300, 1.3),
        Decoration("vent", 2290, 470, 1.4), Decoration("crystal", 3900, 470, 1.8),
        Decoration("vent-stack", 680, 470, 1.3), Decoration("hadal-chimney", 1450, 470, 1.4),
        Decoration("biolume-pillar", 2380, 270, 1.3), Decoration("pressure-rift", 3300, 470, 1.5),
        Decoration("glow-sponge", 4200, 250, 1.2),
        Decoration("friendly-vent-crab", 920, 285, 1.0),
        Decoration("friendly-glow-squid", 3150, 335, 0.9),
        Decoration("friendly-vent-shrimp", 2200, 295, 0.95),
    )
    spawns = (
        EnemySpawnPoint(1000, 260, 1), EnemySpawnPoint(1800, 250, 1),
        EnemySpawnPoint(3200, 320, 3), EnemySpawnPoint(4550, 300, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2040, 420, platforms)
    collectibles = (
        Collectible("sea-berry-16-1", "powerup", 760, 260, "sea-berry"),
        Collectible("golden-krill-16-2", "powerup", 1860, 300, "golden-krill"),
        Collectible("bubble-shell-16-3", "powerup", 3260, 340, "bubble-shell"),
        Collectible("life-16-4", "life", 4000, 410),
        Collectible("checkpoint-16-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("pearl-clam-16", "pearl", 1280, 382),
        Collectible("badge-16", "badge", 2355, 442),
    )
    return CampaignLevel(
        number=16, id="level-16", name="Hadal Depths — Dive 1",
        world_id="hadal-depths", world_name="Hadal Depths",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#061b3a", "#176b83"),
        theme=(("terrain", "#102d50"), ("trim", "#25c6c8"),
               ("accent", "#71f5d1"), ("detail", "#c4fff2"), ("style", "hadal")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )


def _create_hadal_depths_level_seventeen() -> CampaignLevel:
    """Static authored Hadal Depths Dive 2 layout from javascript-final:src/worlds/level-data.js (level 17)."""
    platforms = (
        Platform(0, 480, 610, 80, False, "midnight-rift"),
        Platform(770, 480, 930, 80, False, "sponge-garden"),
        Platform(1840, 480, 900, 80, False, "vent-chasm"),
        Platform(2900, 480, 1900, 80, False, "abyss-gate"),
    )
    hazards = (
        Hazard("rift-current", "vent", 520, 420, 90, 60),
        Hazard("glass-spikes", "spikes", 1330, 458, 100, 22),
        Hazard("smoker-blast", "vent", 2700, 420, 100, 60),
    )
    decorations = (
        Decoration("crystal", 180, 470, 1.4),
        Decoration("vent", 1080, 470, 1.5),
        Decoration("angler", 2250, 290, 1.4),
        Decoration("crystal", 3820, 470, 1.6),
        Decoration("vent-stack", 680, 470, 1.3),
        Decoration("hadal-chimney", 1450, 470, 1.4),
        Decoration("biolume-pillar", 2380, 270, 1.3),
        Decoration("pressure-rift", 3300, 470, 1.5),
        Decoration("glow-sponge", 4200, 250, 1.2),
        Decoration("friendly-vent-crab", 920, 285, 1.0),
        Decoration("friendly-glow-squid", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(1200, 330, 1),
        EnemySpawnPoint(2000, 255, 2),
        EnemySpawnPoint(3200, 265, 3),
        EnemySpawnPoint(4550, 300, 3),
    )
    checkpoint_x, checkpoint_y = _checkpoint_position(2100, 420, platforms)
    collectibles = (
        Collectible("sea-berry-17-1", "powerup", 680, 330, "sea-berry"),
        Collectible("golden-krill-17-2", "powerup", 1930, 260, "golden-krill"),
        Collectible("bubble-shell-17-3", "powerup", 3410, 340, "bubble-shell"),
        Collectible("life-17-4", "life", 4020, 410),
        Collectible("checkpoint-17-5", "checkpoint", checkpoint_x, checkpoint_y),
        Collectible("badge-17", "badge", 2355, 442),
    )
    return CampaignLevel(
        number=17, id="level-17", name="Hadal Depths — Dive 2",
        world_id="hadal-depths", world_name="Hadal Depths",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#061b3a", "#176b83"),
        theme=(("terrain", "#102d50"), ("trim", "#25c6c8"),
               ("accent", "#71f5d1"), ("detail", "#c4fff2"), ("style", "hadal")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )


def _create_hadal_depths_level_eighteen() -> CampaignLevel:
    """Authored Hadal Depths Dive 3 approach and Hadal Sovereign arena."""
    platforms = (
        Platform(0, 480, 800, 80, False, "abyss-threshold"),
        Platform(960, 480, 900, 80, False, "biolume-cavern"),
        Platform(2020, 480, 900, 80, False, "leviathan-rise"),
        Platform(3080, 480, 1720, 80, False, "hadal-throne"),
    )
    hazards = (
        Hazard("throne-vent-a", "vent", 720, 420, 90, 60),
        Hazard("throne-spines", "spikes", 1900, 458, 100, 22),
        Hazard("throne-vent-b", "vent", 2900, 420, 100, 60),
    )
    decorations = (
        Decoration("angler", 350, 300, 1.5),
        Decoration("crystal", 1280, 470, 1.7),
        Decoration("vent", 2440, 470, 1.6),
        Decoration("angler", 3900, 280, 1.6),
        Decoration("vent-stack", 680, 470, 1.3),
        Decoration("hadal-chimney", 1450, 470, 1.4),
        Decoration("biolume-pillar", 2380, 270, 1.3),
        Decoration("pressure-rift", 3300, 470, 1.5),
        Decoration("glow-sponge", 4200, 250, 1.2),
        Decoration("friendly-vent-crab", 920, 285, 1.0),
        Decoration("friendly-glow-squid", 3150, 335, 0.9),
    )
    # Match the archived source level factory nearest supported-floor projection for enemy spawns.
    spawns = (
        EnemySpawnPoint(1100, 340, 1),
        EnemySpawnPoint(1810, 260, 1),
        EnemySpawnPoint(3300, 270, 3),
        EnemySpawnPoint(4550, 315, 3),
    )
    collectibles = (
        Collectible("sea-berry-18-1", "powerup", 700, 442, "sea-berry"),
        Collectible("golden-krill-18-2", "powerup", 2050, 442, "golden-krill"),
        Collectible("bubble-shell-18-3", "powerup", 3260, 442, "bubble-shell"),
        Collectible("life-18-4", "life", 4010, 442),
        Collectible("checkpoint-18-5", "checkpoint", 2180, 465),
        Collectible("badge-18", "badge", 2455, 442),
    )
    return CampaignLevel(
        number=18, id="level-18", name="Hadal Depths — Dive 3",
        world_id="hadal-depths", world_name="Hadal Depths",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#061b3a", "#176b83"),
        theme=(("terrain", "#102d50"), ("trim", "#25c6c8"),
               ("accent", "#71f5d1"), ("detail", "#c4fff2"), ("style", "hadal")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        boss_id="hadal-sovereign",
    )

def _create_nordic_realms_level_nineteen() -> CampaignLevel:
    """Authored Rune Fjords layout from javascript-final:src/worlds/level-data.js (level 19)."""
    platforms = (
        Platform(0, 480, 700, 80, False, "fjord-shore"),
        Platform(860, 480, 880, 80, False, "rune-bridge"),
        Platform(1900, 480, 900, 80, False, "frozen-rootway"),
        Platform(2960, 480, 1840, 80, False, "valhalla-road"),
    )
    hazards = (
        Hazard("rune-thorns", "spikes", 620, 458, 90, 22),
        Hazard("frost-geyser", "vent", 1510, 420, 90, 60),
        Hazard("broken-rune", "spikes", 2760, 458, 100, 22),
    )
    decorations = (
        Decoration("iceberg", 220, 470, 1.5),
        Decoration("snowflake", 1080, 210, 1.4),
        Decoration("statue", 2350, 470, 1.3),
        Decoration("pillar", 3820, 470, 1.5),
        Decoration("rune-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("rune-stones", 2380, 270, 1.3),
        Decoration("fjord-bridge", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-rune-fox", 920, 285, 1.0),
        Decoration("friendly-aurora-ray", 3150, 335, 0.9),
        Decoration("friendly-fjord-whale", 4050, 285, 1.1),
    )
    # Match the archived source level factory nearest-floor projection with 250px clearance from puzzle devices.
    spawns = (
        EnemySpawnPoint(450, 255, 0),
        EnemySpawnPoint(2400, 260, 2),
        EnemySpawnPoint(3100, 330, 3),
        EnemySpawnPoint(4550, 310, 3),
    )
    collectibles = (
        Collectible("sea-berry-19-1", "powerup", 872, 442, "sea-berry"),
        Collectible("golden-krill-19-2", "powerup", 1912, 442, "golden-krill"),
        Collectible("bubble-shell-19-3", "powerup", 3400, 442, "bubble-shell"),
        Collectible("life-19-4", "life", 4000, 442),
        Collectible("checkpoint-19-5", "checkpoint", 2020, 465),
        Collectible("pearl-clam-19", "pearl", 1180, 382),
        Collectible("badge-19", "badge", 2335, 442),
    )
    return CampaignLevel(
        number=19, id="level-19", name="Nordic Realms — Dive 1",
        world_id="nordic-realms", world_name="Nordic Realms",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#173d57", "#9cc9d9"),
        theme=(("terrain", "#496f88"), ("trim", "#d7f3ff"),
               ("accent", "#8bc5df"), ("detail", "#fff2d6"), ("style", "nordic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )


def _create_nordic_realms_level_twenty() -> CampaignLevel:
    """Authored Roots of Yggdrasil layout from javascript-final:src/worlds/level-data.js (level 20)."""
    platforms = (
        Platform(0, 480, 620, 80, False, "yggdrasil-root"),
        Platform(780, 480, 940, 80, False, "bifrost-span"),
        Platform(1850, 480, 900, 80, False, "frost-giant-court"),
        Platform(2910, 480, 1890, 80, False, "rune-cavern"),
    )
    hazards = (
        Hazard("bifrost-crack", "spikes", 500, 458, 90, 22),
        Hazard("niflheim-mist", "vent", 1740, 420, 90, 60),
        Hazard("giant-spines", "spikes", 2720, 458, 110, 22),
    )
    decorations = (
        Decoration("pillar", 190, 470, 1.5),
        Decoration("statue", 1040, 470, 1.4),
        Decoration("snowflake", 2240, 190, 1.6),
        Decoration("iceberg", 3770, 470, 1.7),
        Decoration("rune-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("rune-stones", 2380, 270, 1.3),
        Decoration("fjord-bridge", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-rune-fox", 920, 285, 1.0),
        Decoration("friendly-aurora-ray", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(520, 340, 0),
        EnemySpawnPoint(1650, 255, 1),
        EnemySpawnPoint(3000, 260, 3),
        EnemySpawnPoint(4550, 280, 3),
    )
    collectibles = (
        Collectible("sea-berry-20-1", "powerup", 700, 340, "sea-berry"),
        Collectible("golden-krill-20-2", "powerup", 2030, 255, "golden-krill"),
        Collectible("bubble-shell-20-3", "powerup", 3410, 340, "bubble-shell"),
        Collectible("life-20-4", "life", 4010, 410),
        Collectible("checkpoint-20-5", "checkpoint", 2070, 420),
    )
    return CampaignLevel(
        number=20, id="level-20", name="Nordic Realms — Dive 2",
        world_id="nordic-realms", world_name="Nordic Realms",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#173d57", "#9cc9d9"),
        theme=(("terrain", "#496f88"), ("trim", "#d7f3ff"),
               ("accent", "#8bc5df"), ("detail", "#fff2d6"), ("style", "nordic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
    )



def _create_nordic_realms_level_twenty_one() -> CampaignLevel:
    """Authored Ragnarok Sanctum layout from javascript-final:src/worlds/level-data.js (level 21)."""
    platforms = (
        Platform(0, 480, 820, 80, False, "valhalla-gate"),
        Platform(980, 480, 900, 80, False, "storm-bifrost"),
        Platform(2040, 480, 900, 80, False, "world-tree-court"),
        Platform(3100, 480, 1700, 80, False, "nordic-throne"),
    )
    hazards = (
        Hazard("thor-spark", "vent", 730, 420, 90, 60),
        Hazard("world-root-spikes", "spikes", 1930, 458, 100, 22),
        Hazard("storm-surge", "vent", 2920, 420, 100, 60),
    )
    decorations = (
        Decoration("statue", 280, 470, 1.7),
        Decoration("snowflake", 1260, 190, 1.5),
        Decoration("pillar", 2440, 470, 1.6),
        Decoration("iceberg", 3920, 470, 1.8),
        Decoration("rune-arch", 680, 470, 1.3),
        Decoration("root-pillar", 1450, 470, 1.4),
        Decoration("rune-stones", 2380, 270, 1.3),
        Decoration("fjord-bridge", 3300, 470, 1.5),
        Decoration("aurora-ribbon", 4200, 250, 1.2),
        Decoration("friendly-rune-fox", 920, 285, 1.0),
        Decoration("friendly-aurora-ray", 3150, 335, 0.9),
    )
    spawns = (
        EnemySpawnPoint(1000, 330, 1),
        EnemySpawnPoint(1800, 255, 1),
        EnemySpawnPoint(4000, 265, 3),
        EnemySpawnPoint(4550, 310, 3),
    )
    collectibles = (
        Collectible("sea-berry-21-1", "powerup", 700, 340, "sea-berry"),
        Collectible("golden-krill-21-2", "powerup", 2070, 250, "golden-krill"),
        Collectible("bubble-shell-21-3", "powerup", 3260, 350, "bubble-shell"),
        Collectible("life-21-4", "life", 4010, 410),
        Collectible("checkpoint-21-5", "checkpoint", 2180, 420),
    )
    return CampaignLevel(
        number=21, id="level-21", name="Nordic Realms — Dive 3: Ragnarok Sanctum",
        world_id="nordic-realms", world_name="Nordic Realms",
        width=WORLD_WIDTH, height=WORLD_HEIGHT, start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#173d57", "#9cc9d9"),
        theme=(("terrain", "#496f88"), ("trim", "#d7f3ff"),
               ("accent", "#8bc5df"), ("detail", "#fff2d6"), ("style", "nordic")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles,
        boss_id="frost-jotunn",
    )


def _create_coral_level_one() -> CampaignLevel:
    """Return the authored Coral Coast Dive 1 layout."""
    # Level 1 is an explicit builder, just like every other campaign stage.
    platforms = (
        Platform(0, 480, 760, 80, False, "reef-west"),
        Platform(920, 420, 950, 80, False, "reef-east"),
        Platform(2030, 500, 930, 80, False, "sandbar"),
        Platform(3120, 430, 1680, 80, False, "reef-gate"),
        Platform(600, 430, 190, 18, True, "reef-rise-step"),
        Platform(1200, 365, 220, 18, True, "reef-high-ledge"),
        Platform(2150, 440, 200, 18, True, "sandbar-drop-step"),
        Platform(3000, 390, 220, 18, True, "reef-return-step"),
        Platform(3900, 365, 220, 18, True, "reef-gate-rise"),
        Platform(520, 430, 190, 18, True, "coral-arch"),
        Platform(900, 414, 170, 18, True, "shell-step"),
        Platform(1320, 432, 220, 18, True, "reef-ledge"),
        Platform(1740, 411, 190, 18, True, "anemone-rise"),
        Platform(2130, 430, 210, 18, True, "coral-shelf"),
        Platform(2660, 416, 190, 18, True, "fan-step"),
        Platform(3090, 430, 220, 18, True, "reef-bridge"),
        Platform(3970, 417, 220, 18, True, "gate-step"),
        Platform(1540, 350, 190, 18, True, "bubble-perch"),
        Platform(1580, 280, 210, 18, True, "upper-reef-crown"),
    )
    hazards = (
        Hazard("urchins-1", "spikes", 690, 458, 70, 22),
        Hazard("urchins-2", "spikes", 2510, 478, 90, 22),
    )
    decorations = (
        Decoration("coral", 350, 470, 1.2),
        Decoration("coral", 1510, 470, 1.0),
        Decoration("fan", 2900, 470, 1.3),
        Decoration("shell", 4200, 470, 1.0),
        Decoration("coral-arch", 680, 470, 1.3),
        Decoration("reef-fan", 1450, 470, 1.4),
        Decoration("shell-bed", 2380, 270, 1.3),
        Decoration("coral-tower", 3300, 470, 1.5),
        Decoration("bubble-column", 4200, 250, 1.2),
    )
    enemy_spawn_points = (
        EnemySpawnPoint(300, 360, 0),
        EnemySpawnPoint(1100, 305, 1),
        EnemySpawnPoint(2600, 380, 2),
        EnemySpawnPoint(4500, 320, 3),
    )

    checkpoint_x, checkpoint_y = _checkpoint_position(2200, 420, platforms)
    collectibles = (
        Collectible("sea-berry-1-1", "powerup", 520, 350, "sea-berry"),
        Collectible("golden-krill-1-2", "powerup", 1660, 250, "golden-krill"),
        Collectible("bubble-shell-1-3", "powerup", 3270, 295, "bubble-shell"),
        Collectible("life-1-4", "life", 4200, 360),
        Collectible("checkpoint-1-5", "checkpoint", checkpoint_x, checkpoint_y),
        # javascript-final:src/worlds/level-data.js selects the middle one-way platform for the campaign badge.
        Collectible("pearl-clam-1", "pearl", 1080, 382),
        Collectible("badge-1", "badge", 2740, 378),
    )

    return CampaignLevel(
        number=1,
        id="level-01",
        name="Coral Coast — Dive 1",
        world_id="coral-coast",
        world_name="Coral Coast",
        width=WORLD_WIDTH,
        height=WORLD_HEIGHT,
        start=_campaign_start_position(),
        exit_bounds=_campaign_exit_bounds(WORLD_WIDTH),
        background=("#0b7189", "#43c6ac"),
        theme=(
            ("terrain", "#a94f54"),
            ("trim", "#ffb36b"),
            ("accent", "#ff6f91"),
            ("detail", "#ffe0a8"),
            ("style", "coral"),
        ),
        platforms=platforms,
        hazards=hazards,
        decorations=decorations,
        enemy_spawn_points=enemy_spawn_points,
        collectibles=collectibles,
    )


_LEVEL_BUILDERS = {
    1: _create_coral_level_one,
    2: _create_coral_level_two,
    3: _create_coral_level_three,
    4: _create_sunken_ruins_level_four,
    5: _create_sunken_ruins_level_five,
    6: _create_sunken_ruins_level_six,
    7: _create_deep_trench_level_seven,
    8: _create_deep_trench_level_eight,
    9: _create_deep_trench_level_nine,
    10: _create_kelp_forest_level_ten,
    11: _create_kelp_forest_level_eleven,
    12: _create_kelp_forest_level_twelve,
    13: _create_arctic_ice_shelf_level_thirteen,
    14: _create_arctic_ice_shelf_level_fourteen,
    15: _create_arctic_ice_shelf_level_fifteen,
    16: _create_hadal_depths_level_sixteen,
    17: _create_hadal_depths_level_seventeen,
    18: _create_hadal_depths_level_eighteen,
    19: _create_nordic_realms_level_nineteen,
    20: _create_nordic_realms_level_twenty,
    21: _create_nordic_realms_level_twenty_one,
}

def _create_campaign_level_without_flora(number: int = 1) -> CampaignLevel:
    """Return fresh authored layout data for a supported campaign level."""
    if type(number) is not int or number not in _LEVEL_BUILDERS:
        raise ValueError(f"Campaign level must be an integer from 1 to 21, got {number!r}")
    return _LEVEL_BUILDERS[number]();
# Realm-specific botanical species are paired per campaign stage. Each
# level gets two distinct silhouettes, and every stage in a realm introduces
# a different pair so the full campaign has a broad, discoverable flora set.
_WORLD_FLORA = {
    "coral-coast": (
        ("flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge"),
        ("flora-sea-fan", "flora-tube-sponge", "flora-pearl-anemone"),
    ),
    "sunken-ruins": (
        ("flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge"),
        ("flora-urn-kelp", "flora-relic-fan", "flora-mosaic-coral"),
    ),
    "deep-sea-trench": (
        ("flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge"),
        ("flora-abyssal-ribbon", "flora-ghost-tube-coral", "flora-lantern-sponge"),
    ),
    "kelp-forest": (
        ("flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom"),
        ("flora-spiral-kelp", "flora-bladderwrack", "flora-seagrass-plume"),
    ),
    "arctic-ice-shelf": (
        ("flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone"),
        ("flora-brinicle-algae", "flora-glacier-ribbon", "flora-frost-star"),
    ),
    "hadal-depths": (
        ("flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss"),
        ("flora-vent-plume", "flora-sulfur-lace", "flora-glass-tubeweed"),
    ),
    "nordic-realms": (
        ("flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom"),
        ("flora-rune-fan", "flora-aurora-lily", "flora-fjord-sea-lace"),
    ),
}


_WORLD_LEVEL_ORDER = {
    "coral-coast": (1, 2, 3),
    "sunken-ruins": (4, 5, 6),
    "deep-sea-trench": (7, 8, 9),
    "kelp-forest": (10, 11, 12),
    "arctic-ice-shelf": (13, 14, 15),
    "hadal-depths": (16, 17, 18),
    "nordic-realms": (19, 20, 21),
}

def _flora_species_for_level(level: CampaignLevel) -> tuple[str, str, int]:
    try:
        primary_kinds, secondary_kinds = _WORLD_FLORA[level.world_id]
        level_order = _WORLD_LEVEL_ORDER[level.world_id]
    except KeyError as error:
        raise ValueError(f"No campaign flora is configured for world {level.world_id!r}") from error
    try:
        species_index = level_order.index(level.number)
    except ValueError as error:
        raise ValueError(f"Campaign level {level.number} is not registered in world {level.world_id!r}") from error
    return primary_kinds[species_index], secondary_kinds[species_index], species_index


def create_campaign_level(number: int = 1) -> CampaignLevel:
    """Return a campaign level with two distinct flora species from its realm."""
    level = _apply_swim_through_campaign_geometry(
        _create_campaign_level_without_flora(number)
    )
    primary_kind, secondary_kind, species_index = _flora_species_for_level(level)
    # Species selection follows the explicit level order for this world, not
    # the campaign's global level number.
    species = (
        (primary_kind, level.width * 0.28, 190 + species_index * 18, 1.10),
        (secondary_kind, level.width * 0.73, 235 - species_index * 14, 1.25),
    )
    flora = tuple(
        Decoration(kind, x, y, scale)
        for kind, x, y, scale in species
    )
    result = replace(level, decorations=level.decorations + flora)
    validate_campaign_level(result)
    return result
