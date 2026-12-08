"""Player seedshots, collectible effects and simple hazard damage."""

from __future__ import annotations

from dataclasses import dataclass

from .models import Player, Projectile
from .world import CampaignLevel


@dataclass(frozen=True, slots=True)
class DamageResult:
    life_lost: bool
    shield_consumed: bool
    recovered: bool


class PlayerCombat:
    """Player seedshots using the original 560 px/s and 220 ms cooldown."""

    def __init__(self, *, cooldown: float = 0.22, speed: float = 560.0) -> None:
        self.cooldown = cooldown
        self.speed = speed
        self.elapsed = cooldown
        self.projectiles: list[Projectile] = []

    def shoot(self, player: Player) -> bool:
        if self.elapsed < self.cooldown:
            return False
        self.elapsed = 0.0
        x = player.x + player.width + 2 if player.facing > 0 else player.x - 10
        y = player.y + player.height * 0.48
        if player.double_shot:
            self.projectiles.append(Projectile(x, y - 3, self.speed * player.facing, -65))
            self.projectiles.append(Projectile(x, y + 3, self.speed * player.facing, 65))
        else:
            self.projectiles.append(Projectile(x, y, self.speed * player.facing))
        return True

    def update(self, delta_time: float, level_width: float) -> None:
        dt = max(0.0, min(delta_time, 1 / 30))
        self.elapsed += dt
        for projectile in self.projectiles:
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            if projectile.x < 0 or projectile.x > level_width:
                projectile.alive = False
        self.projectiles = [shot for shot in self.projectiles if shot.alive]


class WorldInteractions:
    """Applies Level 1 pickups, checkpoints, hazards and void recovery."""

    POWER_UPS = {
        "sea-berry": (1.4, 1.0),
        "golden-krill": (1.8, 1.35),
        "bubble-shell": (1.0, 1.0),
        "double-shot": (1.0, 1.0),
    }

    def __init__(self, level: CampaignLevel, player: Player, starting_lives: int = 3) -> None:
        self.level = level
        self.player = player
        self.starting_lives = starting_lives
        self.lives = starting_lives
        self.score = 0
        self.collected_ids: set[str] = set()
        self.checkpoint = level.start
        self.damage_cooldown = 0.0
        self.last_message = "Explore the reef"

    @staticmethod
    def _overlaps(
        ax: float, ay: float, aw: float, ah: float,
        bx: float, by: float, bw: float, bh: float,
    ) -> bool:
        return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by

    def _collect(self, item_id: str) -> bool:
        if item_id in self.collected_ids:
            return False
        self.collected_ids.add(item_id)
        return True

    def _apply_power_up(self, power_up: str) -> None:
        if power_up not in self.POWER_UPS:
            return
        previous = self.player.active_power_up
        if power_up == "bubble-shell":
            if previous is None:
                self.player.active_power_up = power_up
        elif power_up == "golden-krill":
            self.player.active_power_up = power_up
        elif power_up == "sea-berry":
            if previous != "golden-krill":
                self.player.active_power_up = power_up
        else:
            self.player.active_power_up = power_up

        current = self.player.active_power_up
        if current == "sea-berry":
            self.player.size_scale, self.player.jump_scale = self.POWER_UPS[current]
        elif current == "golden-krill":
            self.player.size_scale, self.player.jump_scale = self.POWER_UPS[current]
        self.player.protection_hits = 1
        self.player.double_shot = current == "double-shot"

    def damage(self, *, reason: str = "hazard") -> DamageResult:
        player = self.player
        if self.damage_cooldown > 0 or player.invulnerability_seconds > 0:
            return DamageResult(False, False, False)

        self.damage_cooldown = 1.1
        player.invulnerability_seconds = 1.1
        if player.protection_hits > 0:
            player.protection_hits = 0
            if player.active_power_up == "bubble-shell":
                player.active_power_up = None
            self.last_message = "Bubble shield absorbed the hit"
            return DamageResult(False, True, False)

        self.lives -= 1
        self.last_message = f"Hit by {reason} — {self.lives} lives left"
        player.x, player.y = self.checkpoint
        player.vx = player.vy = 0.0
        player.size_scale = 1.0
        player.jump_scale = 1.0
        player.double_shot = False
        player.active_power_up = None
        if self.lives <= 0:
            self.lives = self.starting_lives
            self.checkpoint = self.level.start
            self.last_message = "Pod recovered — back to the reef entrance"
            return DamageResult(True, False, True)
        return DamageResult(True, False, False)

    def update(self, delta_time: float) -> None:
        dt = max(0.0, min(delta_time, 1 / 30))
        self.damage_cooldown = max(0.0, self.damage_cooldown - dt)
        self.player.invulnerability_seconds = max(0.0, self.player.invulnerability_seconds - dt)

        player = self.player
        for hazard in self.level.hazards:
            if self._overlaps(
                player.x, player.y, player.width, player.height,
                hazard.x, hazard.y, hazard.width, hazard.height,
            ):
                self.damage(reason=hazard.kind)
                break

        if player.y > self.level.height + 120:
            self.damage(reason="the deep")

        for item in self.level.collectibles:
            if item.id in self.collected_ids:
                continue
            if not self._overlaps(player.x, player.y, player.width, player.height, item.x - 12, item.y - 12, 24, 24):
                continue
            if not self._collect(item.id):
                continue
            if item.kind == "checkpoint":
                self.checkpoint = (item.x, item.y)
                self.last_message = "Checkpoint activated"
            elif item.kind == "life":
                self.lives = min(99, self.lives + 1)
                self.last_message = "Bonus life collected"
            elif item.kind == "powerup" and item.power_up:
                self._apply_power_up(item.power_up)
                self.last_message = item.power_up.replace("-", " ").title() + " collected"
            elif item.kind == "badge":
                self.score += 1000
                self.last_message = "Coral Coast badge collected"
