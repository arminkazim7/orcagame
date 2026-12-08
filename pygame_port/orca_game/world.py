"""Authored campaign layout data translated from src/worlds/level-data.js.

Only the first campaign level is migrated in this slice. Unsupported levels fail
explicitly rather than silently presenting the practice scene as campaign data.
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import GROUND_Y, WORLD_HEIGHT, WORLD_WIDTH
from .models import Platform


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


@dataclass(frozen=True, slots=True)
class Collectible:
    id: str
    kind: str
    x: float
    y: float
    power_up: str | None = None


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


def _checkpoint_position(
    authored_x: float,
    authored_y: float,
    platforms: tuple[Platform, ...],
) -> tuple[float, float]:
    candidates = []
    for platform in platforms:
        supported_x = max(platform.x + 8, min(platform.x + platform.width - 38, authored_x))
        distance = abs(supported_x - authored_x) + abs(platform.y - authored_y) * 0.05
        candidates.append((distance, platform, supported_x))
    _, support, supported_x = min(candidates, key=lambda candidate: candidate[0])
    return supported_x, support.y - 15


def create_campaign_level(number: int = 1) -> CampaignLevel:
    """Return a fresh immutable campaign level; currently level 1 is ported."""
    if number != 1:
        raise NotImplementedError(
            f"Campaign level {number} has not been migrated to Python yet"
        )

    # Direct translation of AUTHORED_LEVELS[0] in src/worlds/level-data.js.
    platforms = (
        Platform(0, 480, 760, 80, False, "reef-west"),
        Platform(920, 480, 950, 80, False, "reef-east"),
        Platform(2030, 480, 930, 80, False, "sandbar"),
        Platform(3120, 480, 1680, 80, False, "reef-gate"),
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
        Hazard("urchins-2", "spikes", 2510, 458, 90, 22),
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
        EnemySpawnPoint(1100, 365, 1),
        EnemySpawnPoint(2600, 315, 2),
        EnemySpawnPoint(4500, 320, 3),
    )

    checkpoint_x, checkpoint_y = _checkpoint_position(2200, 420, platforms)
    collectibles = (
        Collectible("sea-berry-1-1", "powerup", 520, 350, "sea-berry"),
        Collectible("golden-krill-1-2", "powerup", 1660, 250, "golden-krill"),
        Collectible("bubble-shell-1-3", "powerup", 3270, 345, "bubble-shell"),
        Collectible("life-1-4", "life", 4200, 410),
        Collectible("checkpoint-1-5", "checkpoint", checkpoint_x, checkpoint_y),
        # levels.js selects the middle one-way platform for the campaign badge.
        Collectible("badge-1", "badge", 2740, 378),
    )

    return CampaignLevel(
        number=1,
        id="level-01",
        name="Coral Coast — Dive 1",
        world_id="coral-coast",
        world_name="Coral Coast",
        width=4_800,
        height=WORLD_HEIGHT,
        start=(80, GROUND_Y - 48),
        exit_bounds=(4_690, GROUND_Y - 90, 70, 90),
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
