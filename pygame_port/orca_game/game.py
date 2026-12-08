"""Pygame application state and frame orchestration."""

from __future__ import annotations

from .camera import Camera
from .combat import PlayerCombat, WorldInteractions
from .config import SIMULATION_STEP, WINDOW_HEIGHT, WINDOW_WIDTH
from .controls import InputState
from .models import Player
from .physics import SwimPhysics
from .world import create_campaign_level


class Game:
    """Owns the migrated campaign slice, player simulation and camera."""

    CHARACTER_TYPES = ("orca", "raccoon", "octopus", "fox")

    def __init__(self) -> None:
        self.world = create_campaign_level(1)
        self.player = Player(x=self.world.start[0], y=self.world.start[1])
        self.input = InputState()
        self.physics = SwimPhysics()
        self.combat = PlayerCombat()
        self.interactions = WorldInteractions(self.world, self.player)
        self.camera = Camera(
            viewport_width=WINDOW_WIDTH,
            viewport_height=WINDOW_HEIGHT,
            world_width=self.world.width,
            world_height=self.world.height,
        )
        self.camera.follow(self.player)
        self.elapsed_seconds = 0.0
        self.running = True

    @property
    def lives(self) -> int:
        return self.interactions.lives

    @property
    def score(self) -> int:
        return self.interactions.score

    def select_character(self, character_type: str) -> None:
        if character_type not in self.CHARACTER_TYPES:
            raise ValueError(f"Unknown playable character: {character_type}")
        self.player.character_type = character_type
        self.interactions.last_message = f"{character_type.title()} selected"

    def update(self, delta_time: float) -> None:
        if not self.running:
            return
        dt = max(0.0, min(float(delta_time), 1.0 / 15.0))
        self.elapsed_seconds += dt
        remaining = dt
        while remaining > 1e-9:
            step = min(remaining, SIMULATION_STEP)
            self.physics.update(self.player, step, self.input, self.world.platforms)
            self.combat.update(step, self.world.width)
            if self.input.is_down("shoot"):
                self.combat.shoot(self.player)
            self.interactions.update(step)
            remaining -= step
        self.camera.follow(self.player)

    def stop(self) -> None:
        self.running = False
        self.input.release_all()
