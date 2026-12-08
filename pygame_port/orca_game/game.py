"""Pygame application state, gameplay and first migrated campaign level."""

from __future__ import annotations

import math

from .camera import Camera
from .config import GROUND_Y, SIMULATION_STEP, WINDOW_HEIGHT, WINDOW_WIDTH
from .controls import InputState
from .enemies import WalkerSystem
from .models import Platform, Player, Projectile
from .physics import SwimPhysics
from .bosses import BossEncounter
from .puzzle import LevelOnePuzzle, LevelTwoPuzzle, NoPuzzle
from .world import CampaignLevel, create_campaign_level
from .sprites import SUPPORTED_CHARACTERS


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


class Game:
    """Owns the migrated campaign slice, gameplay state, simulation and camera."""

    def __init__(self, level_number: int = 1, difficulty: str = "easy") -> None:
        if level_number not in (1, 2, 3):
            raise NotImplementedError("The Python runtime currently plays Coral Coast levels 1–3 only")
        self.world: CampaignLevel = create_campaign_level(level_number)
        self.difficulty = difficulty
        self.player = Player(x=self.world.start[0], y=self.world.start[1])
        self.player.invulnerability_seconds = 0.9
        self.input = InputState()
        self.physics = SwimPhysics()
        self.puzzle = (
            LevelOnePuzzle() if level_number == 1
            else LevelTwoPuzzle() if level_number == 2
            else NoPuzzle()
        )
        # One shared encounter system owns all fifteen regular enemy types.
        self.walkers = WalkerSystem(self.world, difficulty=difficulty)
        self.camera = Camera(
            viewport_width=WINDOW_WIDTH,
            viewport_height=WINDOW_HEIGHT,
            world_width=self.world.width,
            world_height=self.world.height,
        )
        self.camera.follow(self.player)

        self.elapsed_seconds = 0.0
        self.running = True
        self.level_complete = False

        self.lives = 3
        self.score = 0
        self.deaths = 0
        self.badges: set[int] = set()
        self.collected_ids: set[str] = set()
        self.checkpoint: tuple[float, float] | None = None

        self.status_message = (
            "Awaken all six reef devices to open the exit."
            if level_number == 1
            else "Follow the anemone sequence and move the pearl shell onto its plate."
            if level_number == 2
            else "Enter the guardian arena and defeat the Coral Warden."
        )
        self.status_remaining = 0.0
        self.interact_was_held = False
        self.shoot_cooldown = 0.0
        self.projectiles: list[Projectile] = []
        self.freeze_seconds = 0.0
        self.fall_recovery_seconds = 0.0

        # The Coral Warden only enters after the player reaches its authored arena.
        self.boss_encounter: BossEncounter | None = None
        self.boss_defeated = False
        self.boss_arena: tuple[float, float, float, float] | None = None
        self.boss_trigger_x: float | None = None
        if self.world.boss_id == BossEncounter.BOSS_ID:
            arena_floor = next(
                (platform for platform in reversed(self.world.platforms)
                 if platform.id == "boss-arena"),
                None,
            )
            if arena_floor is None:
                raise ValueError("Coral Warden level is missing its authored boss-arena platform")
            self.boss_arena = (
                arena_floor.x, arena_floor.y, arena_floor.width, 210.0
            )
            self.boss_trigger_x = max(0.0, arena_floor.x - 480.0)

        self._closed_gate = Platform(1240, 48, 52, 432, False, "upper-reef-seal")
        self._seedshot_shelf = Platform(680, 418, 430, 18, True, "seedshot-reef-shelf")
        self.active_platforms = list(self.world.platforms)
        self._sync_puzzle_geometry()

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

        dt = max(0.0, min(float(delta_time), 1.0 / 15.0))
        self.elapsed_seconds += dt
        self.status_remaining = max(0.0, self.status_remaining - dt)
        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        self.freeze_seconds = max(0.0, self.freeze_seconds - dt)
        self.fall_recovery_seconds = max(0.0, self.fall_recovery_seconds - dt)

        remaining = dt
        while remaining > 1e-9 and not self.level_complete:
            step = min(remaining, SIMULATION_STEP)
            self._step(step)
            remaining -= step

        self.camera.follow(self.player)

    def _step(self, dt: float) -> None:
        self.player.invulnerability_seconds = max(0.0, self.player.invulnerability_seconds - dt)
        self.puzzle.update(dt)
        self._sync_puzzle_geometry()
        self.puzzle.update_currents(self.player)

        if self.freeze_seconds <= 0:
            self.physics.update(self.player, dt, self.input, self.active_platforms)
        else:
            self.player.vx = 0.0
            self.player.vy = 0.0

        # Match the source runtime's authored vertical ceiling and level bounds.
        self.player.y = max(48.0, self.player.y)
        if self.player.vy < 0 and self.player.y <= 48:
            self.player.vy = 0.0
        self.player.x = max(0.0, min(self.world.width - self.player.width, self.player.x))

        self._maybe_start_boss()
        if self.boss_encounter is not None:
            for event in self.boss_encounter.update(dt, self.player):
                if event == "contact":
                    self._take_damage("Coral Warden")
                elif event == "projectile":
                    self._take_damage(
                        "Coral Warden fireball",
                        amount=BossEncounter.PROJECTILE_DAMAGE,
                    )
                elif event == "defeated":
                    self.boss_defeated = True
                    self._set_message("Coral Warden defeated. Swim to the exit.", 6.0)

        for event, enemy in self.walkers.update(dt, self.player, self.active_platforms):
            if event == "stomp":
                self.score += 250
                self._set_message(f"{enemy.type.title()} defeated by a stomp. +250 points.")
            elif event == "contact":
                self._take_damage(enemy.type)
            elif event == "projectile":
                self._take_damage(f"{enemy.type} projectile")

        self._update_shooting(dt)
        self._update_projectiles(dt)
        self._try_interact()
        self._apply_hazards()
        self._check_void_fall()
        self._collect_items()
        self._check_exit()

    def _maybe_start_boss(self) -> None:
        if (
            self.boss_encounter is not None
            or self.boss_arena is None
            or self.boss_trigger_x is None
            or self.player.x + self.player.width < self.boss_trigger_x
        ):
            return
        self.boss_encounter = BossEncounter(
            self.boss_arena,
            difficulty=self.difficulty,
            world_bounds=(self.world.width, self.world.height),
        )
        self._set_message("The Coral Warden emerges. Use seedshots to defeat it.", 5.0)

    def _set_message(self, message: str, duration: float = 2.4) -> None:
        self.status_message = message
        self.status_remaining = duration

    def _sync_puzzle_geometry(self) -> None:
        if self.world.number != 1:
            return
        has_gate = self._closed_gate in self.active_platforms
        if self.puzzle.states["bubble-vent"] and has_gate:
            self.active_platforms.remove(self._closed_gate)
        elif not self.puzzle.states["bubble-vent"] and not has_gate:
            self.active_platforms.append(self._closed_gate)

        has_shelf = self._seedshot_shelf in self.active_platforms
        if self.puzzle.states["seedshot-bud"] and not has_shelf:
            self.active_platforms.append(self._seedshot_shelf)
        elif not self.puzzle.states["seedshot-bud"] and has_shelf:
            self.active_platforms.remove(self._seedshot_shelf)

    def _try_interact(self) -> None:
        self.puzzle.nearest(self.player)
        held = self.input.is_down("interact")
        if held and not self.interact_was_held:
            before = self.puzzle.progress
            message = self.puzzle.interact(self.player)
            after = self.puzzle.progress
            self._set_message(message)
            if after != before and self.puzzle.completed:
                message = (
                    "The reef gate is awake. Swim to the exit."
                    if self.world.number == 1
                    else "The garden lantern is lit. Swim to the exit."
                )
                self._set_message(message, 5.0)
        self.interact_was_held = held

    def _update_shooting(self, dt: float) -> None:
        if not self.input.is_down("shoot") or self.shoot_cooldown > 0:
            return
        self.shoot_cooldown = 0.22
        x = self.player.x + self.player.width + 2 if self.player.facing > 0 else self.player.x - 10
        y = self.player.y + self.player.height * 0.48
        if self.player.double_shot:
            self.projectiles.append(Projectile(x, y - 3, 560 * self.player.facing, -65))
            self.projectiles.append(Projectile(x, y + 3, 560 * self.player.facing, 65))
        else:
            self.projectiles.append(Projectile(x, y, 560 * self.player.facing))

    def _update_projectiles(self, dt: float) -> None:
        for projectile in self.projectiles:
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            if projectile.x < 0 or projectile.x > self.world.width:
                projectile.alive = False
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
                if self.puzzle.activate_seedshot_bud():
                    self._set_message(self.puzzle.last_hint)
                elif self.puzzle.last_hint:
                    self._set_message(self.puzzle.last_hint)
                projectile.alive = False
                continue

            if (
                self.boss_encounter is not None
                and self.boss_encounter.hit_by_projectile(
                    projectile.x, projectile.y, projectile.radius
                )
            ):
                projectile.alive = False
                if self.boss_encounter.boss.defeated:
                    self._set_message("The Coral Warden has fallen. Hold position during its collapse.", 3.0)
                else:
                    self._set_message(
                        f"Coral Warden hit. {self.boss_encounter.boss.health}/"
                        f"{self.boss_encounter.boss.max_health} health remaining.",
                        1.2,
                    )
                continue

            hit, defeated = self.walkers.hit_by_projectile(
                projectile.x, projectile.y, projectile.radius
            )
            if hit:
                projectile.alive = False
                if defeated:
                    self.score += 250
                    self._set_message("Enemy defeated. +250 points.")

        self.projectiles = [item for item in self.projectiles if item.alive]

    def _collect_items(self) -> None:
        player = self.player
        for item in self.world.collectibles:
            if item.id in self.collected_ids:
                continue
            if not _overlaps(player.x, player.y, player.width, player.height, item.x, item.y, 30, 30):
                continue

            self.collected_ids.add(item.id)
            if item.kind == "powerup":
                self._apply_power_up(item.power_up or "")
            elif item.kind == "life":
                self.lives = min(99, self.lives + 1)
                self._set_message("Bonus life collected.")
            elif item.kind == "checkpoint":
                self.checkpoint = (item.x, item.y - player.height)
                self._set_message("Checkpoint activated.")
            elif item.kind == "badge":
                self.badges.add(self.world.number)
                self._set_message("Coral Coast badge collected.")

    def _set_size(self, scale: float) -> None:
        player = self.player
        feet = player.y + player.height
        player.size_scale = max(0.65, min(2.25, float(scale)))
        player.y = feet - player.height

    def _apply_power_up(self, power_up: str) -> None:
        player = self.player
        current = player.active_power_up

        if power_up == "sea-berry":
            if current != "golden-krill":
                self._set_size(1.4)
                player.jump_scale = 1.0
                player.active_power_up = "sea-berry"
            player.double_shot = False
        elif power_up == "golden-krill":
            self._set_size(1.8)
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

    def _take_damage(self, source: str, amount: int = 1) -> bool:
        player = self.player
        damage = max(1, int(amount))
        if player.invulnerability_seconds > 0:
            return False

        if player.protection_hits > 0:
            player.protection_hits -= 1
            player.invulnerability_seconds = 0.65
            if player.protection_hits == 0 and player.active_power_up == "bubble-shell":
                player.active_power_up = None
            self._set_message("Bubble protection absorbed the hit.")
            return False

        player.invulnerability_seconds = 1.1
        player.vy = -230.0
        player.vx = -player.facing * 110.0
        self.lives = max(0, self.lives - damage)
        self._set_message(f"Hit by {source} ({damage} damage). Lives remaining: {self.lives}.")
        if self.lives <= 0:
            self._recover_at_checkpoint()
        return True

    def _apply_hazards(self) -> None:
        player = self.player
        if player.invulnerability_seconds > 0:
            return
        for hazard in self.world.hazards:
            if _overlaps(
                player.x, player.y, player.width, player.height,
                hazard.x, hazard.y, hazard.width, hazard.height,
            ):
                self._take_damage(hazard.id)
                break

    def _clear_power_up(self) -> None:
        self._set_size(1.0)
        self.player.jump_scale = 1.0
        self.player.protection_hits = 0
        self.player.active_power_up = None
        self.player.double_shot = False

    def _respawn(self, position: tuple[float, float], *, invulnerability: float, freeze: float) -> None:
        x, saved_y = position
        # Match WorldSystem.#respawnAtStart: choose the first supporting platform
        # under the saved checkpoint/start position, then settle the player on it.
        feet = saved_y + self.player.height - 2
        supports = [
            platform for platform in self.world.platforms
            if x + self.player.width > platform.x
            and x < platform.x + platform.width
            and platform.y >= feet
        ]
        support = min(supports, key=lambda platform: platform.y, default=None)
        if support is None:
            support = next(
                (
                    platform for platform in self.world.platforms
                    if not platform.one_way
                    and x + self.player.width > platform.x
                    and x < platform.x + platform.width
                ),
                None,
            )
        self.player.x = x
        self.player.y = support.y - self.player.height if support else saved_y
        self.player.vx = 0.0
        self.player.vy = 0.0
        self.player.grounded = support is not None
        self.player.invulnerability_seconds = invulnerability
        self.freeze_seconds = freeze

    def _recover_at_checkpoint(self) -> None:
        self.deaths += 1
        self.lives = 3
        self._clear_power_up()
        destination = self.checkpoint or self.world.start
        self._respawn(destination, invulnerability=1.5, freeze=0.75)
        self.projectiles.clear()
        self._set_message("Pod recovered at the checkpoint. Three lives restored.", 4.0)

    def _check_void_fall(self) -> None:
        if self.player.y <= GROUND_Y + 120 or self.fall_recovery_seconds > 0:
            return
        self.lives -= 1
        self.fall_recovery_seconds = 0.6
        if self.lives <= 0:
            self._recover_at_checkpoint()
            return
        self._respawn(self.world.start, invulnerability=1.1, freeze=0.6)
        self._set_message(f"Fell into the deep. Lives remaining: {self.lives}.")

    def _check_exit(self) -> None:
        x, y, width, height = self.world.exit_bounds
        if not _overlaps(
            self.player.x, self.player.y, self.player.width, self.player.height,
            x, y, width, height,
        ):
            return
        if self.world.boss_id and not self.boss_defeated:
            self._set_message("The Coral Warden still guards this exit. Defeat it first.")
            return
        if not self.puzzle.completed:
            solved, total = self.puzzle.progress
            self._set_message(f"The route is still sealed. Complete the puzzle objectives ({solved}/{total}).")
            return
        self.level_complete = True
        self._set_message(f"{self.world.world_name} — Dive {self.world.number} complete.", 60.0)

    def stop(self) -> None:
        self.running = False
        self.input.release_all()
